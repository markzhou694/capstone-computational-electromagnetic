"""Check the retarded surface integral against an exact electric dipole.

Exact sphere fields -> existing surface integral -> exact observer fields.
No FDTD solve or PML is used. This benchmark prescribes an ideal point
dipole; it is NOT the finite-volume custom_current in fdtd_3d.py.
All quantities use the same normalized units as the rest of the project.
"""

from importlib import import_module
from pathlib import Path
import numpy as np
from plot_fields import save_dipole_comparison, save_reconstruction_error


# ===== 1. Editable parameters =====
EPSILON = 1.0
MU = 1.0                     # Homogeneous medium; c = 1/sqrt(EPSILON*MU).
CENTER = (0.0, 0.0, 0.0)     # Both the dipole position and sphere center.
P0 = (1.0, -1.0, 1.0)        # Peak dipole moment VECTOR, not current density.
PULSE_DURATION = 1.0
RADIUS = 0.325
POINT = (0.45, 0.10, 0.05)   # Must be outside the sphere.
N_THETA = 128                 # Latitude rings; no pole samples.
N_PHI = 128                   # Samples on each ring.
DT = 0.005
T_END = 2.5                  # Include the pulse and all delayed contributions.


def dipole_moment(times, p0=None, duration=None):
    """Return p, dp/dt, d2p/dt2, each with shape times.shape + (3,).

    p(t) = P0*sin(pi*t/PULSE_DURATION)**4 for 0 < t < PULSE_DURATION,
    and zero otherwise. Its first two derivatives also vanish at the ends.
    P0 is a moment, not J: the ideal source is J(x,t) = p_dot(t)*delta(x-CENTER).
    Optional p0/duration override the file settings for other benchmarks.
    """
    times = np.asarray(times, dtype=float)
    duration = PULSE_DURATION if duration is None else duration
    omega = np.pi / duration
    active = (times > 0) & (times < duration) # time mask for the pulse 
    phase = omega * np.clip(times, 0.0, duration)
    pulse = np.where(active, np.sin(phase)**4, 0.0)
    first = np.where(active, omega*(np.sin(2*phase) - 0.5*np.sin(4*phase)), 0.0)
    second = np.where(active, 2*omega**2*(np.cos(2*phase) - np.cos(4*phase)), 0.0)
    moment = np.asarray(P0 if p0 is None else p0, dtype=float)
    return pulse[..., None]*moment, first[..., None]*moment, second[..., None]*moment


def dipole_fields(points, times, *, epsilon=None, mu=None, center=None, p0=None, duration=None):
    """Exact E,H at points (Np,3) and times (Nt,); return two (Nt,Np,3) arrays.

    At r=|x-CENTER|>0, u=(x-CENTER)/r, evaluate p and its derivatives at t-r/c:
      E = -dt(A) - grad(phi), with -dt(A) = -mu*p_ddot/(4*pi*r).
      -grad(phi) = [ (3*u*(u.p)-p)/r**3 + (3*u*(u.p_dot)-p_dot)/(c*r**2)
                     + u*(u.p_ddot)/(c**2*r) ] / (4*pi*epsilon).
      H = [ p_dot x u/r**2 + p_ddot x u/(c*r) ] / (4*pi)
    Keep the near, induction AND radiation terms; no far-field approximation.
    Optional keywords override the file settings without changing globals.
    Reference: https://web.mit.edu/6.013_book/www/chapter12/12.2.html
    """
    epsilon = EPSILON if epsilon is None else epsilon
    mu = MU if mu is None else mu
    center = CENTER if center is None else center
    c = 1 / np.sqrt(epsilon*mu)
    displacement = np.asarray(points, dtype=float) - np.asarray(center)
    r = np.linalg.norm(displacement, axis=1)[None, :, None]
    if np.any(r == 0):
        raise ValueError("The ideal dipole field is singular at CENTER.")
    u = displacement[None, :, :] / r
    retarded_times = np.asarray(times)[:, None] - r[0, :, 0]/c
    p, p_dot, p_ddot = dipole_moment(retarded_times, p0, duration)
    minus_dt_A = -mu * p_ddot / (4*np.pi*r)
    #minus_grad_phi = (
   #     (3*u*np.sum(u*p, axis=-1, keepdims=True) - p)/r**3
   #     + (3*u*np.sum(u*p_dot, axis=-1, keepdims=True) - p_dot)/(c*r**2)
   #     + u*np.sum(u*p_ddot, axis=-1, keepdims=True)/(c**2*r)
   # ) / (4*np.pi*epsilon)
  




    #electric = minus_dt_A + minus_grad_phi


    electric = (
    (3*u*np.sum(u*p, axis=-1, keepdims=True) - p) / r**3
    + (3*u*np.sum(u*p_dot, axis=-1, keepdims=True) - p_dot) / (c*r**2)
    + np.cross(u, np.cross(u, p_ddot)) / (c**2*r)
    ) / (4*np.pi*epsilon)


    magnetic = (np.cross(p_dot, u)/r**2 + np.cross(p_ddot, u)/(c*r)) / (4*np.pi)
    return electric, magnetic


def check_error(n_theta=N_THETA, n_phi=N_PHI, dt=DT):
    """Reconstruct one point from exact sphere data and return error histories.

    The output contains times (Nt,), E/H and exact E/H (Nt,3), and vector
    error/norm curves (Nt,). dt and angular counts override the top settings
    for refinement checks. No spatial Yee grid or FDTD source is involved.
    """
    if not np.isfinite([EPSILON, MU, PULSE_DURATION, RADIUS, dt, T_END]).all() or min(
            EPSILON, MU, PULSE_DURATION, RADIUS, dt, T_END) <= 0:
        raise ValueError("Material constants, pulse duration, radius and times must be positive.")
    if (not isinstance(n_theta, (int, np.integer)) or n_theta < 2
            or not isinstance(n_phi, (int, np.integer)) or n_phi < 4):
        raise ValueError("Use at least 2 latitude rings and 4 longitude samples.")
    center, point = np.asarray(CENTER, dtype=float), np.asarray(POINT, dtype=float)
    distance = np.linalg.norm(point-center)
    if distance <= RADIUS:
        raise ValueError("POINT must be strictly outside the sphere.")
    c = 1 / np.sqrt(EPSILON*MU)
    # A sphere signal can contribute until Tp + R/c + (distance+R)/c.
    # Include this tail even though the exact observer pulse ends earlier.
    if T_END < PULSE_DURATION + (distance + 2*RADIUS)/c:
        raise ValueError("Increase T_END to include all delayed sphere contributions.")
    steps = int(np.ceil(T_END/dt))  # Round the observation end outward.
    if steps < 2:
        raise ValueError("Use a smaller DT: at least three time samples are needed.")
    times = np.arange(steps+1)*dt

    # Midpoints in theta; equally spaced phi. No duplicate poles or seam.
    theta = (np.arange(n_theta) + 0.5)*np.pi/n_theta
    phi = np.arange(n_phi)*2*np.pi/n_phi
    theta, phi = np.meshgrid(theta, phi, indexing="ij")
    normals = np.column_stack(((np.sin(theta)*np.cos(phi)).ravel(),
                               (np.sin(theta)*np.sin(phi)).ravel(), np.cos(theta).ravel()))
    points = center + RADIUS*normals
    # Integrate R**2*sin(theta) dtheta dphi over each latitude-longitude patch.
    edges = np.linspace(0, np.pi, n_theta+1)
    ring_weights = RADIUS**2*(2*np.pi/n_phi)*(np.cos(edges[:-1])-np.cos(edges[1:]))
    weights = np.repeat(ring_weights, n_phi)  # sum(weights) = 4*pi*RADIUS**2.

    electric, magnetic = dipole_fields(points, times)
    surface = dict(center=center, radius=RADIUS, points=points, normals=normals,
                   weights=weights, times=times, electric=electric, magnetic=magnetic,
                   epsilon=EPSILON, mu=MU)
    # Import the existing script without running its main/FDTD simulation.
    near_to_far = import_module("near-to-far-field")
    comparison = near_to_far.reconstruct_fields(surface, point, times=times)
    exact_E, exact_H = dipole_fields([point], times)

    # At one point, D_F(t) = |F_rec(t)-F_exact(t)|, A_F(t) = |F_exact(t)|.
    # Peak-normalized error = D_F(t)/max_t A_F(t).
    # Relative time-L2 error = sqrt(sum_t D_F(t)**2 / sum_t A_F(t)**2).
    # The common dt cancels. These are vector norms, not spatial L2 norms.
    for key, label, exact in (("electric", "E", exact_E[:, 0]),
                               ("magnetic", "H", exact_H[:, 0])):
        difference = np.linalg.norm(comparison[key]-exact, axis=1)
        reference_norm = np.linalg.norm(exact, axis=1)
        peak, time_norm = reference_norm.max(), np.linalg.norm(reference_norm)
        comparison["reference_" + key] = exact
        comparison["absolute_" + label] = difference
        comparison["reference_norm_" + label] = reference_norm
        comparison["peak_normalized_" + label] = (
            difference/peak if peak > 0 else np.full_like(difference, np.nan))
        comparison["relative_time_l2_" + label] = (
            np.linalg.norm(difference)/time_norm if time_norm > 0 else np.nan)
    comparison.update(center=center, radius=RADIUS, moment=np.asarray(P0),
                      pulse_duration=PULSE_DURATION, dt=dt, n_theta=n_theta, n_phi=n_phi)
    return comparison


def main(output_dir=None):
    """Run one analytic benchmark; save signed fields, error plots and NPZ data."""
    print("Analytic dipole check: exact surface data; no FDTD solve.", flush=True)
    comparison = check_error(N_THETA, N_PHI, DT)
    if output_dir is None:
        output_dir = Path(__file__).resolve().parents[1] / "outputs" / "analytic_dipole"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    data_path = output_dir / "analytic_dipole_validation.npz"
    np.savez(data_path, **comparison)
    print(f"Sphere: R={RADIUS:g}, {N_THETA} x {N_PHI} points; dt={DT:g}")
    for label in ("E", "H"):
        relative = comparison["peak_normalized_" + label]
        maximum = relative.max()
        print(f"{label}: relative time-L2 = {comparison['relative_time_l2_' + label]:.6%}; "
              f"maximum peak-normalized error = {maximum:.6%}")
    print(save_dipole_comparison(comparison, output_dir))
    print(save_reconstruction_error(comparison, output_dir, reference_label="Exact"))
    print(data_path)
    return comparison


if __name__ == "__main__":
    main()
