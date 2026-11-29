"""Exact dipole -> sphere E/H -> vector spherical modes -> exterior E/H.

Run this file to save fields and error plots. No FDTD, FFT or direct surface
Green-function sum is used. The exact dipole supplies sphere data and an
independent observer reference; the reconstruction itself knows no source.

Assumptions: a homogeneous lossless exterior, outgoing fields, zero initial
fields, and zero net enclosed charge. All sources must be inside the sphere.
This readable baseline is intended for LOW angular orders, not large-L work.

Mathematics (real orthonormal harmonics on the unit sphere):
    Y = Y_lm,  Psi = grad_Omega(Y)/sqrt(l*(l+1)),  Phi = n x Psi.
    e_lm(t) = integral (n.E(R,n,t))*Y_lm(n) dOmega; similarly for h_lm.
The radial E/H coefficients determine the outgoing electric/magnetic modes.
They are not independent scalar wave solutions: Maxwell supplies the
tangential components, including the near-field terms.

Let s be the Laplace variable, z=s*R/c, q=R/r, and
    a_k = (l+k)! / (2**k * k! * (l-k)!),
    P_l(z;q) = sum_{k=0}^l a_k*q**k*z**(l-k).
The outgoing radial transfer is
    e_lm(r,s)/e_lm(R,s) = q**2 * exp(-s*(r-R)/c) * P_l(z;q)/P_l(z;1).
It follows from k_l(s*r/c)/r, the outgoing modified spherical Bessel solution.
In code the rational part is a small causal ODE, integrated by scipy.lsim;
the delay is interpolated in time. No frequency samples are calculated.

Sources: https://dlmf.nist.gov/10.49.E12 (finite Bessel expansion),
https://doi.org/10.1029/2011RS004670 (time-domain electromagnetic multipoles).
This radial-trace implementation is not a reproduction of that paper's
equivalent-dipole interface. It uses the same outgoing Maxwell solutions.
"""

from math import factorial
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.signal import lsim
from scipy.special import sph_harm_y
from analytic_dipole_check import dipole_fields
from plot_fields import save_dipole_comparison, save_reconstruction_error


# ===== 1. Editable parameters; same units as the existing dipole check =====
EPSILON, MU = 1.0, 1.0
CENTER = (0.0, 0.0, 0.0)       # Sphere center.
SOURCE_OFFSET = (0.0, 0.0, 0.0) # Dipole relative to CENTER; its norm must be < RADIUS.
P0 = (1.0, -1.0, 1.0)
PULSE_DURATION = 1.0
RADIUS = 0.325
POINT = (0.45, 0.10, 0.05)     # Any point strictly outside the sphere.
L_MAX = 1                      # Centered dipole needs l=1; displaced sources need more.
N_THETA, N_PHI = 32, 64         # Latitude midpoints and uniform longitudes.
DT = 0.005
T_END = 2.5                    # End of SPHERE recording, not the distant arrival time.


def vector_harmonic(normals, degree, order):
    """Return real Y (Ns,), Psi/Phi (Ns,3) for unit directions (Ns,3).

    Positive m uses sqrt(2)*Re(Y_lm); negative m uses sqrt(2)*Im(Y_l,|m|).
    m=0 uses Y_l0. All three bases use the same real convention.
    Angular-momentum ladder identities avoid division by sin(theta), so
    observation points on the polar axis are supported too.
    """
    n = np.asarray(normals, dtype=float)
    theta = np.arccos(np.clip(n[:, 2], -1.0, 1.0))
    phi = np.mod(np.arctan2(n[:, 1], n[:, 0]), 2*np.pi)
    l, m = degree, abs(order)
    Y = sph_harm_y(l, m, theta, phi)
    upper = np.zeros_like(Y) if m == l else (
        np.sqrt((l-m)*(l+m+1))*sph_harm_y(l, m+1, theta, phi))
    lower = np.sqrt((l+m)*(l-m+1))*sph_harm_y(l, m-1, theta, phi)
    angular_momentum = np.column_stack(((upper+lower)/2, (upper-lower)/(2j), m*Y))
    Psi = -1j*np.cross(n, angular_momentum)/np.sqrt(l*(l+1))
    Phi = np.cross(n, Psi)
    if order == 0:
        return Y.real, Psi.real, Phi.real
    if order > 0:
        return np.sqrt(2)*Y.real, np.sqrt(2)*Psi.real, np.sqrt(2)*Phi.real
    return np.sqrt(2)*Y.imag, np.sqrt(2)*Psi.imag, np.sqrt(2)*Phi.imag


def project_surface(surface, l_max=L_MAX):
    """Project a sphere history onto radial E/H modes; return a dictionary.

    Input is the existing surface format: times (Nt,), electric/magnetic
    (Nt,Ns,3), unit normals (Ns,3), AREA weights (Ns,), center, radius,
    epsilon, mu. Components are Cartesian and E/H must be time-aligned.
    Output electric_radial/magnetic_radial have shape (Nt,L_MAX*(L_MAX+2)).
    This accepts FDTD histories too; this file's default test uses exact data.
    """
    if not isinstance(l_max, (int, np.integer)) or l_max < 1:
        raise ValueError("L_MAX must be a positive integer.")
    times = np.asarray(surface["times"], dtype=float)
    radius, epsilon, mu = (float(surface[key]) for key in ("radius", "epsilon", "mu"))
    if not np.isfinite([radius, epsilon, mu]).all() or min(radius, epsilon, mu) <= 0:
        raise ValueError("Radius, epsilon and mu must be positive and finite.")
    if (times.ndim != 1 or len(times) < 3 or not np.isfinite(times).all()
            or times[0] != 0 or times[1] <= 0
            or not np.allclose(np.diff(times), times[1], rtol=1e-10, atol=0)):
        raise ValueError("Use at least three uniform time samples starting at zero.")
    normals = np.asarray(surface["normals"], dtype=float)
    weights = np.asarray(surface["weights"], dtype=float)/radius**2  # dS -> dOmega.
    if (normals.ndim != 2 or normals.shape[1] != 3 or weights.shape != normals.shape[:1]
            or not np.isfinite(normals).all() or not np.isfinite(weights).all()
            or np.any(weights <= 0) or not np.allclose(np.linalg.norm(normals, axis=1), 1)):
        raise ValueError("Provide unit normals and positive area weights on the sphere.")
    radial_fields = []
    for key in ("electric", "magnetic"):
        field = np.asarray(surface[key], dtype=float)
        if field.shape != (len(times), len(normals), 3) or not np.isfinite(field).all():
            raise ValueError("E/H must be finite arrays with shape (Nt,Ns,3).")
        if np.any(field[0] != 0):
            raise ValueError("This causal reconstruction assumes zero initial fields.")
        radial_fields.append(np.sum(field*normals, axis=2))
    degrees, orders, basis = [], [], []
    for l in range(1, l_max+1):
        for m in range(-l, l+1):
            degrees.append(l)
            orders.append(m)
            basis.append(vector_harmonic(normals, l, m)[0])
    weighted_basis = np.asarray(basis).T*weights[:, None]
    return dict(times=times, radius=radius, center=np.asarray(surface["center"], dtype=float),
                epsilon=epsilon, mu=mu, degrees=np.array(degrees), orders=np.array(orders),
                electric_radial=radial_fields[0] @ weighted_basis,
                magnetic_radial=radial_fields[1] @ weighted_basis)


def propagate_mode(values, degree, source_times, times, radius, distance, c):
    """Return one mode's radial/tangential coefficients and radial time derivative.

    P(z;q)/P(z;1) acts on the recorded radial coefficient. Q(z;q) is the
    same numerator with its k-th coefficient multiplied by k.
    For its responses f(t), g(t), Maxwell and the radial derivative give
        radial = q**2*f(t-delay),
        tangent = -q**2*[r/c*f_dot(t-delay)+g(t-delay)]/sqrt(l*(l+1)).
    Both E and H use this rule. Cross-polarized components are formed below.
    lsim integrates a zero-state ODE with linearly interpolated input. Time
    differentiation and delayed interpolation are second-order for smooth data.
    Centered differentiation is offline post-processing; it can smear a
    sampled wavefront by one timestep despite the causal continuum transfer.
    """
    l = int(degree)
    coefficients = np.array([factorial(l+k)/(2**k*factorial(k)*factorial(l-k))
                             for k in range(l+1)])
    q = radius/distance
    numerator = coefficients*q**np.arange(l+1)
    correction = np.arange(l+1)*numerator
    # Coefficients are in descending powers of z. Use u=c*t/R as ODE time.
    _, response, _ = lsim((np.vstack((numerator, correction)), coefficients),
                          U=values, T=c*source_times/radius)
    derivative = np.gradient(response[:, 0], source_times, edge_order=2)
    retarded = times-(distance-radius)/c
    f = np.interp(retarded, source_times, response[:, 0], left=0)
    g = np.interp(retarded, source_times, response[:, 1], left=0)
    df = np.interp(retarded, source_times, derivative, left=0)
    radial = q**2*f
    tangent = -q**2*(distance/c*df+g)/np.sqrt(l*(l+1))
    return radial, tangent, q**2*df


def reconstruct_fields(modes, point, times=None):
    """Evaluate outgoing E/H at one exterior point using only the saved modes.

    Returns times (No,), point (3,), electric/magnetic (No,3). No source
    function or exact field is called here. Default times shift the recorded
    interval by (r-R)/c. Requests needing future data are rejected.
    """
    point = np.asarray(point, dtype=float)
    center = modes["center"]
    if point.shape != (3,) or center.shape != (3,) or not np.isfinite([point, center]).all():
        raise ValueError("Point and center must be finite three-component vectors.")
    radius = modes["radius"]
    displacement = point-center
    r = np.linalg.norm(displacement)
    if r <= radius:
        raise ValueError("The observation point must be strictly outside the sphere.")
    n = displacement/r
    epsilon, mu = modes["epsilon"], modes["mu"]
    c = 1/np.sqrt(epsilon*mu)
    source_times = modes["times"]
    delay = (r-radius)/c
    times = source_times+delay if times is None else np.asarray(times, dtype=float)
    if (times.ndim != 1 or len(times) == 0 or not np.isfinite(times).all()
            or np.any(times < 0) or np.any(np.diff(times) <= 0)):
        raise ValueError("Observation times must be finite, nonnegative and increasing.")
    if times[-1] > source_times[-1]+delay+1e-12*max(1, source_times[-1]+delay):
        raise ValueError("Record more sphere data: requested time exceeds causal coverage.")
    electric = np.zeros((len(times), 3))
    magnetic = np.zeros_like(electric)
    for index, (l, m) in enumerate(zip(modes["degrees"], modes["orders"])):
        Y, Psi, Phi = vector_harmonic(n[None, :], l, m)
        er, ep, de = propagate_mode(modes["electric_radial"][:, index], l,
                                    source_times, times, radius, r, c)
        hr, hp, dh = propagate_mode(modes["magnetic_radial"][:, index], l,
                                    source_times, times, radius, r, c)
        # curl E=-mu*H_t, curl H=epsilon*E_t fix these signs and units.
        et = mu*r*dh/np.sqrt(l*(l+1))
        ht = -epsilon*r*de/np.sqrt(l*(l+1))
        electric += er[:, None]*Y[0]*n + ep[:, None]*Psi[0] + et[:, None]*Phi[0]
        magnetic += hr[:, None]*Y[0]*n + hp[:, None]*Psi[0] + ht[:, None]*Phi[0]
    if not np.isfinite(electric).all() or not np.isfinite(magnetic).all():
        raise ValueError("Nonfinite modal output: check input scale and angular order.")
    return dict(times=times, point=point, electric=electric, magnetic=magnetic)


def check_error(l_max=L_MAX, n_theta=N_THETA, n_phi=N_PHI, dt=DT):
    """Exact sphere -> spherical reconstruction -> exact observer, without FDTD."""
    if not np.isfinite([EPSILON, MU, RADIUS, dt, T_END, PULSE_DURATION]).all() or min(
            EPSILON, MU, RADIUS, dt, T_END, PULSE_DURATION) <= 0:
        raise ValueError("Material constants, lengths and times must be positive.")
    if (not isinstance(l_max, (int, np.integer)) or l_max < 1
            or not isinstance(n_theta, (int, np.integer)) or n_theta < l_max+1
            or not isinstance(n_phi, (int, np.integer)) or n_phi < max(4, 2*l_max+1)):
        raise ValueError("Use L_MAX>=1, N_THETA>=L_MAX+1, N_PHI>=max(4,2*L_MAX+1).")
    center, offset = np.asarray(CENTER, dtype=float), np.asarray(SOURCE_OFFSET, dtype=float)
    if center.shape != (3,) or offset.shape != (3,) or not np.isfinite([center, offset]).all():
        raise ValueError("CENTER and SOURCE_OFFSET must be finite three-component vectors.")
    if np.linalg.norm(offset) >= RADIUS:
        raise ValueError("The dipole must be strictly inside the sphere.")
    c = 1/np.sqrt(EPSILON*MU)
    if T_END < PULSE_DURATION+(RADIUS+np.linalg.norm(offset))/c+2*dt:
        raise ValueError("Increase T_END to record the full sphere pulse and two extra samples.")
    source_times = np.arange(int(np.ceil(T_END/dt))+1)*dt
    theta = (np.arange(n_theta)+0.5)*np.pi/n_theta
    phi = np.arange(n_phi)*2*np.pi/n_phi
    theta, phi = np.meshgrid(theta, phi, indexing="ij")
    normals = np.column_stack(((np.sin(theta)*np.cos(phi)).ravel(),
                               (np.sin(theta)*np.sin(phi)).ravel(), np.cos(theta).ravel()))
    edges = np.linspace(0, np.pi, n_theta+1)
    weights = np.repeat(RADIUS**2*(2*np.pi/n_phi)*(np.cos(edges[:-1])-np.cos(edges[1:])), n_phi)
    points = center+RADIUS*normals
    exact_settings = dict(epsilon=EPSILON, mu=MU, center=center+offset,
                          p0=P0, duration=PULSE_DURATION)
    electric, magnetic = dipole_fields(points, source_times, **exact_settings)
    surface = dict(times=source_times, center=center, radius=RADIUS, weights=weights,
                   normals=normals, electric=electric, magnetic=magnetic,
                   epsilon=EPSILON, mu=MU)
    modes = project_surface(surface, l_max)
    comparison = reconstruct_fields(modes, POINT)
    exact_E, exact_H = dipole_fields([POINT], comparison["times"], **exact_settings)
    # Vector errors at one point. A common dt cancels in the time-L2 ratio.
    # peak_error(t)=|F_rec-F_exact|/max_t|F_exact|,
    # time_L2=sqrt(sum_t|F_rec-F_exact|**2 / sum_t|F_exact|**2).
    for key, label, exact in (("electric", "E", exact_E[:, 0]),
                               ("magnetic", "H", exact_H[:, 0])):
        difference = np.linalg.norm(comparison[key]-exact, axis=1)
        norm = np.linalg.norm(exact, axis=1)
        comparison["reference_"+key] = exact
        comparison["absolute_"+label] = difference
        comparison["reference_norm_"+label] = norm
        if norm.max() > 0:
            comparison["peak_normalized_"+label] = difference/norm.max()
            comparison["relative_time_l2_"+label] = np.linalg.norm(difference)/np.linalg.norm(norm)
        else:
            comparison["peak_normalized_"+label] = np.full_like(norm, np.nan)
            comparison["relative_time_l2_"+label] = np.nan
    comparison.update(center=center, source_offset=offset, radius=RADIUS, moment=np.asarray(P0),
                      epsilon=EPSILON, mu=MU, pulse_duration=PULSE_DURATION, dt=dt,
                      l_max=l_max, n_theta=n_theta, n_phi=n_phi, source_times=source_times,
                      mode_degrees=modes["degrees"], mode_orders=modes["orders"],
                      electric_radial=modes["electric_radial"], magnetic_radial=modes["magnetic_radial"])
    return comparison


def main(output_dir=None):
    """Run this independent benchmark; keep plotting in plot_fields.py."""
    print("Spherical dipole check: exact sphere data; causal modal propagation.", flush=True)
    start = perf_counter()
    result = check_error(L_MAX, N_THETA, N_PHI, DT)
    result["calculation_seconds"] = perf_counter()-start
    output_dir = Path(output_dir) if output_dir is not None else (
        Path(__file__).resolve().parents[1]/"outputs"/"spherical_dipole")
    output_dir.mkdir(parents=True, exist_ok=True)
    data_path = output_dir/"spherical_dipole_validation.npz"
    np.savez(data_path, **result)
    print(f"L_MAX={L_MAX}; {L_MAX*(L_MAX+2)} angular modes per radial field; "
          f"{N_THETA} x {N_PHI} samples; dt={DT:g}")
    print(f"Calculation: {result['calculation_seconds']:.3f} s (excluding plotting)")
    for label in ("E", "H"):
        print(f"{label}: relative time-L2 = {result['relative_time_l2_'+label]:.6%}; "
              f"maximum peak-normalized error = {result['peak_normalized_'+label].max():.6%}")
    print(save_dipole_comparison(result, output_dir, method_label="Spherical"))
    print(save_reconstruction_error(result, output_dir, reference_label="Exact"))
    print(data_path)
    return result


if __name__ == "__main__":
    main()
