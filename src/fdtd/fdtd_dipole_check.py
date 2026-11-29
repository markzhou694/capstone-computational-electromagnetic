"""Validate Yee FDTD -> sphere E/H -> retarded integral against exact fields.

Run this file once for one FDTD grid. All settings are below; normalized units.
The benchmark is a point electric dipole in a homogeneous unbounded medium.
It uses the existing solver, spatial interpolation and retarded integral.
Finite-grid source deposition and PML error are INCLUDED in this comparison.
The separate analytic_dipole_check.py still tests integration alone.
"""

from importlib import import_module
from pathlib import Path
import numpy as np
from analytic_dipole_check import dipole_moment, dipole_fields
from field_extraction import trilinear
from run_metrics import timed_solve
from plot_fields import save_dipole_comparison, save_reconstruction_error, save_fdtd_dipole_error


# ===== 1. Editable parameters =====
GRID_N =120                  # FDTD cells PER AXIS: GRID_N**3 cells in total.
BOX_HALF_WIDTH = 1.0         # Computational box [-A,A]**3; h = 2*A/GRID_N.
CFL = 0.7                   # dt <= CFL*h/(c*sqrt(3)); final time is reached exactly.
PML_LENGTH = 0.4             # Thickness inside each wall; rounded up to whole cells.
PML_ORDER = 3
PML_REFLECTION = 1e-10       # Design target, not a bound on numerical reflection.
EPSILON = 1.0
MU = 1.0                    # Uniform medium; c = 1/sqrt(EPSILON*MU).
CENTER = (0.0, 0.0, 0.0)
P0 = (1.0, -1.0, 1.0)       # Peak dipole moment vector, NOT current density.
PULSE_DURATION = 1.0
RADIUS = 0.325               # Sphere centered on the dipole.
POINT = (0.45, 0.10, 0.05)  # Outside sphere, inside physical box for the direct probe.
N_THETA = 256               # Sphere integration counts; independent of GRID_N.
N_PHI =256
T_END = 2.5


def exact_fields(points, times):
    """Return exact E/H (Nt,Np,3) for THIS file's moment and medium."""
    return dipole_fields(points, times, epsilon=EPSILON, mu=MU, center=CENTER,
                         p0=P0, duration=PULSE_DURATION)


def dipole_current(x, y, z, time, h, dt, *, center=None, p0=None, duration=None):
    """Return Jx,Jy,Jz on the supplied native Yee grid at time=(n+1/2)*dt.

    Continuum source: J(x,t) = p_dot(t)*delta(x-CENTER).
    Discrete source: J_alpha = delta_h * (p_alpha(t+dt/2)-p_alpha(t-dt/2))/dt.
    delta_h = product_d max(1-|x_d-CENTER_d|/h,0) / h**3.
    On EACH staggered grid, sum(delta_h)*h**3 = 1 and its centroid is CENTER.
    Thus changing GRID_N does not change the dipole moment. The time average
    makes dt*sum_n J telescope: no artificial final source charge is left.
    This regularizes the point source over neighboring edges, shrinking with h.
    Optional center/p0/duration let other benchmarks reuse the deposition
    without changing this module's source settings.
    """
    center = CENTER if center is None else center
    p0 = P0 if p0 is None else p0
    duration = PULSE_DURATION if duration is None else duration
    previous = dipole_moment(time-dt/2, p0, duration)[0]
    following = dipole_moment(time+dt/2, p0, duration)[0]
    rate = (following-previous)/dt
    wx = np.maximum(1-np.abs((x-center[0])/h), 0.0)
    wy = np.maximum(1-np.abs((y-center[1])/h), 0.0)
    wz = np.maximum(1-np.abs((z-center[2])/h), 0.0)
    delta = wx*wy*wz/h**3
    return rate[0]*delta, rate[1]*delta, rate[2]*delta


def record_fdtd(grid_n=GRID_N, half_width=BOX_HALF_WIDTH,
                n_theta=N_THETA, n_phi=N_PHI, time_steps=None):
    """Run the actual solver; return sphere histories, probe and surface norms.

    Only the sphere/probe histories are retained, not full 3D time histories.
    H is time-aligned by yee_solver. Each component is interpolated from its
    own Yee positions. Exact fields are used ONLY for comparison, never to
    supply the numerical sphere values or overwrite evolved fields.
    time_steps can fix identical times when moving walls at fixed spacing.
    """
    if not isinstance(grid_n, (int, np.integer)) or grid_n < 4:
        raise ValueError("GRID_N must be an integer >= 4.")
    if not np.isfinite([half_width, EPSILON, MU, PML_LENGTH, PULSE_DURATION, RADIUS, T_END]).all() or min(
            half_width, EPSILON, MU, PML_LENGTH, PULSE_DURATION, RADIUS, T_END) <= 0:
        raise ValueError("Lengths, material constants and durations must be positive.")
    if (not 0 < CFL <= 1 or not isinstance(n_theta, (int, np.integer))
            or not isinstance(n_phi, (int, np.integer)) or n_theta < 2 or n_phi < 4):
        raise ValueError("Require 0<CFL<=1, N_THETA>=2 and N_PHI>=4.")
    center, point = np.asarray(CENTER, dtype=float), np.asarray(POINT, dtype=float)
    h = 2*half_width/grid_n
    c = 1/np.sqrt(EPSILON*MU)
    pml_cells = int(np.ceil(PML_LENGTH/h))
    b = half_width-pml_cells*h
    # The deposited source and the interpolation stencil each extend at most one cell diagonal.
    if RADIUS <= 2*np.sqrt(3)*h or np.max(np.abs(center))+RADIUS+np.sqrt(3)*h >= b:
        raise ValueError("Refine grid or enlarge box: sphere/stencils need clearance from source and PML.")
    if np.linalg.norm(point-center) <= RADIUS or np.max(np.abs(point))+h >= b:
        raise ValueError("POINT must be outside sphere and more than one cell inside PML.")
    if T_END < PULSE_DURATION+(np.linalg.norm(point-center)+2*RADIUS)/c:
        raise ValueError("Increase T_END to cover all delayed sphere contributions.")
    if time_steps is None:
        time_steps = int(np.ceil(T_END/(CFL*h/(c*np.sqrt(3)))))
    if not isinstance(time_steps, (int, np.integer)) or time_steps < 2:
        raise ValueError("time_steps must be an integer >= 2.")
    dt = T_END/time_steps

    theta = (np.arange(n_theta)+.5)*np.pi/n_theta
    phi = np.arange(n_phi)*2*np.pi/n_phi
    theta, phi = np.meshgrid(theta, phi, indexing="ij")
    normals = np.column_stack(((np.sin(theta)*np.cos(phi)).ravel(),
                              (np.sin(theta)*np.sin(phi)).ravel(), np.cos(theta).ravel()))
    points = center+RADIUS*normals
    edges = np.linspace(0, np.pi, n_theta+1)
    weights = np.repeat(RADIUS**2*(2*np.pi/n_phi)*(np.cos(edges[:-1])-np.cos(edges[1:])), n_phi)
    sample_points = np.vstack((points, point))
    nodes = np.linspace(-half_width, half_width, grid_n+1)
    centers = (nodes[:-1]+nodes[1:])/2
    e_axes = ((centers, nodes, nodes), (nodes, centers, nodes), (nodes, nodes, centers))
    h_axes = ((nodes, centers, centers), (centers, nodes, centers), (centers, centers, nodes))
    surface = dict(center=center, radius=RADIUS, points=points, normals=normals,
                   weights=weights, epsilon=EPSILON, mu=MU,
                   times=[], electric=[], magnetic=[], probe_electric=[], probe_magnetic=[],
                   surface_absolute_E=[], surface_absolute_H=[],
                   surface_reference_norm_E=[], surface_reference_norm_H=[])

    def record(time, electric, unused_centers, magnetic):
        surface["times"].append(time)
        exact_E, exact_H = exact_fields(points, [time])
        for key, label, fields, axes, exact in (
                ("electric", "E", electric, e_axes, exact_E[0]),
                ("magnetic", "H", magnetic, h_axes, exact_H[0])):
            sampled = np.column_stack([trilinear(field, axis, sample_points)
                                       for field, axis in zip(fields, axes)])
            values = sampled[:-1]
            surface[key].append(values)
            surface["probe_"+key].append(sampled[-1])
            # Surface L2: sqrt(sum_q w_q * sum_xyz |F_fdtd-F_exact|**2).
            difference = np.sqrt(np.sum(weights[:, None]*(values-exact)**2))
            norm = np.sqrt(np.sum(weights[:, None]*exact**2))
            surface["surface_absolute_"+label].append(difference)
            surface["surface_reference_norm_"+label].append(norm)

    def current(x, y, z, time):
        return dipole_current(x, y, z, time, h, dt)

    print(f"FDTD: {grid_n}^3, box=[{-half_width:g},{half_width:g}]^3, h={h:g}, dt={dt:.6g}", flush=True)
    print(f"PML length={pml_cells*h:g}; sphere R={RADIUS:g}, {n_theta*n_phi} samples", flush=True)
    result = timed_solve("Dipole FDTD", bounds=[(-half_width, half_width)]*3,
                         cells=(grid_n,)*3, end_time=T_END, time_steps=time_steps, cfl=CFL,
                         epsilon=EPSILON, mu=MU, current_density=current,
                         pml_cells=pml_cells, pml_order=PML_ORDER, pml_reflection=PML_REFLECTION,
                         on_frame=record, frame_every=1)
    for key, values in surface.items():
        if isinstance(values, list):
            surface[key] = np.asarray(values)
    surface.update(grid_n=grid_n, half_width=half_width, h=h, dt=result["dt"],
                   steps=result["steps"], pml_cells=pml_cells, pml_length=pml_cells*h,
                   wall_seconds=result["performance"]["wall_seconds"])
    return surface  # Full-grid final E/H can now be released.


def run_check(grid_n=GRID_N, half_width=BOX_HALF_WIDTH,
              n_theta=N_THETA, n_phi=N_PHI, time_steps=None):
    """Return exact/probe/reconstructed point fields and all three error curves.

    Each test uses D(t)=|F_num-F_exact| and A(t)=|F_exact| at the same time.
    Sphere uses area-weighted L2 norms; probe/reconstruction use vector norms.
    Peak-normalized curve: D(t)/max_t A(t).
    Relative time-L2: sqrt(sum_t D(t)**2 / sum_t A(t)**2); common dt cancels.
    Includes source deposition, FDTD, E/H interpolation and PML errors;
    reconstruction additionally includes quadrature and delay/derivative errors.
    """
    surface = record_fdtd(grid_n, half_width, n_theta, n_phi, time_steps)
    near_to_far = import_module("near-to-far-field")
    result = near_to_far.reconstruct_fields(surface, POINT, times=surface["times"])
    exact_E, exact_H = exact_fields([POINT], surface["times"])
    for key, label, exact in (("electric", "E", exact_E[:, 0]), ("magnetic", "H", exact_H[:, 0])):
        result["reference_"+key] = exact
        result["probe_"+key] = surface["probe_"+key]
        reference = np.linalg.norm(exact, axis=1)
        probe_error = np.linalg.norm(surface["probe_"+key]-exact, axis=1)
        reconstructed_error = np.linalg.norm(result[key]-exact, axis=1)
        for prefix, difference, norm in (
                ("surface_", surface["surface_absolute_"+label], surface["surface_reference_norm_"+label]),
                ("probe_", probe_error, reference), ("", reconstructed_error, reference)):
            peak, time_norm = norm.max(), np.linalg.norm(norm)
            result[prefix+"absolute_"+label] = difference
            result[prefix+"reference_norm_"+label] = norm
            result[prefix+"peak_normalized_"+label] = (
                difference/peak if peak > 0 else np.full_like(difference, np.nan))
            result[prefix+"relative_time_l2_"+label] = (
                np.linalg.norm(difference)/time_norm if time_norm > 0 else np.nan)
    for key in ("grid_n", "half_width", "h", "dt", "steps", "pml_cells", "pml_length", "wall_seconds"):
        result[key] = surface[key]
    result.update(center=np.asarray(CENTER), radius=RADIUS, moment=np.asarray(P0),
                  pulse_duration=PULSE_DURATION, n_theta=n_theta, n_phi=n_phi,
                  pml_order=PML_ORDER, pml_reflection=PML_REFLECTION, cfl=CFL)
    return result


def main(output_dir=None):
    """Run ONE FDTD simulation, reconstruct, print errors and save plots/data."""
    result = run_check(GRID_N, BOX_HALF_WIDTH, N_THETA, N_PHI)
    if output_dir is None:
        output_dir = Path(__file__).resolve().parents[1] / "outputs" / "fdtd_dipole"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir/"fdtd_dipole_validation.npz"
    np.savez(path, **result)
    print("Relative time-L2 error against EXACT fields:")
    for prefix, label in (("surface_", "FDTD surface"), ("probe_", "FDTD probe"), ("", "Reconstructed")):
        print(f"{label}: E={result[prefix+'relative_time_l2_E']:.6%}, "
              f"H={result[prefix+'relative_time_l2_H']:.6%}")
    print(save_fdtd_dipole_error(result, output_dir))
    print(save_dipole_comparison(result, output_dir))
    print(save_reconstruction_error(result, output_dir, reference_label="Exact"))
    print(path)
    return result


if __name__ == "__main__":
    main()
