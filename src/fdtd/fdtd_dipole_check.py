"""Validate Yee FDTD -> sphere E/H -> retarded integral against exact fields.

Run this file to record three sphere samplings per Yee solve on all
refinement grids and compare them at the largest N. Each grid is solved once.
Use --spatial-study for the fixed-angular refinement across Yee grids.
That comparison saves convergence.pdf, distance_errors.pdf and orders.csv.
Sphere histories are saved under surfaces/ after each solve. Reconstruct them
again with --surface-files file1.npz file2.npz --output-dir output_folder.
The benchmark is a point electric dipole in a homogeneous unbounded medium.
It uses the existing solver, spatial interpolation and retarded integral.
Finite-grid source deposition and PML error are INCLUDED in this comparison.
The separate analytic_dipole_check.py still tests integration alone.
run_check() provides an in-box probe comparison. run_refinement() retains
the original single-distance benchmark at the radius of FAR_POINT.
"""

from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import fdtd_3d
import freq
from analytic_dipole_check import dipole_moment, dipole_fields
from figure_style import sphere_sampling_label, boundary_label
from field_extraction import trilinear_sampler
from run_metrics import timed_solve
from plot_fields import save_dipole_comparison, save_reconstruction_error


# ===== 1. Editable parameters =====
GRID_N = None                # None: shared spectral/phase grid plan; integer: explicit convergence-test override.
INITIAL_N = 24               # Minimum/initial sampling grid for the planner.
PHASE_TOL_DEG = None         # None reads freq.PHASE_TOL_DEG; or set e.g. 1.0 here.
BOX_HALF_WIDTH = 1.0         # Computational box [-A,A]**3; h = 2*A/N_selected.
CFL = 0.7                   # dt <= CFL*h/(c*sqrt(3)); final time is reached exactly.
PML_LENGTH = 0.4             # Thickness inside each wall; rounded up to whole cells.
PML_ORDER = 3
PML_REFLECTION = 1e-10       # Design target, not a bound on numerical reflection.
PML_TYPE = "cpml"           # Set "pml" to reproduce the original absorber.
CPML_KAPPA_MAX = 1.0
CPML_ALPHA_MAX = 0.05
EPSILON = 1.0
MU = 1.0                    # Uniform medium; c = 1/sqrt(EPSILON*MU).
CENTER = (0.0, 0.0, 0.0)
P0 = (1.0, -1.0, 1.0)       # Peak dipole moment vector, NOT current density.
PULSE_DURATION = 1.0
RADIUS = 0.325               # Sphere centered on the dipole.
POINT = (0.45, 0.10, 0.05)  # Outside sphere, inside physical box for the direct probe.
FAR_POINT = (100.0, 100.0, 100.0)  # Exact-field validation outside the FDTD box; no direct probe.
OBSERVER_DISTANCES = (0.5, 1.0, 5.0, 10.0, 100.0)  # Radii measured from CENTER.
# Additional observation directions used at every radius.
EXTRA_DIRECTIONS = ((2, 3, 1), (3, -2, 1))
RANDOM_DIRECTION_COUNT = 6   # Set to zero to run only the prescribed observers.
RANDOM_DIRECTION_SEED = 2026
N_THETA = 1024              # Sphere integration counts; independent of GRID_N.
N_PHI = 1024
T_END = 1.5
REFINEMENT_CELL_OFFSETS = (0, 16, 32, 56, 80, 104, 128, 144)  # Added to the phase-selected base count.
REFINEMENT_N_THETA, REFINEMENT_N_PHI = 128,128  # Fixed across the refinement sweep.
ANGULAR_SAMPLINGS = (64, 128, 256)  # Each m gives m polar rings by m azimuthal samples.
TAIL_DELAY = 0.05  # Start measuring after the exact pulse ends plus this delay.


def current_waveform(t):
    """Current's temporal factor g(t)=p_dot(t) for a unit dipole moment.

    For 0<t<T: g=(pi/T)*(sin(2*pi*t/T)-sin(4*pi*t/T)/2); else zero.
    Use the benchmark current spectrum, not fdtd_3d.custom_current's spectrum.
    """
    return float(dipole_moment(t, (1., 0., 0.), PULSE_DURATION)[1][0])


def configure_grid(half_width=BOX_HALF_WIDTH):
    """Shared dispersion design with L=RADIUS (the FDTD propagation distance).

    lambda=c_min/fmax, S=CFL*c_min/(sqrt(3)*c_max), phi in radians:
    h_limit=lambda*sqrt(3*phi*lambda/(pi**3*(1-S**2)*RADIUS)).
    Round N upward to an even number, keeping h=2*A/N <= h_limit.
    Propagation from sphere to FAR_POINT uses the Green kernel, not Yee steps;
    its distance does not enter this FDTD dispersion estimate.
    """
    if (np.ndim(EPSILON) or np.ndim(MU) or
            not np.isfinite([EPSILON, MU]).all() or min(EPSILON, MU) <= 0):
        raise ValueError('Exact dipole validation requires uniform positive scalar epsilon and mu.')
    settings = dict(bounds=[(-half_width, half_width)]*3, cells=(INITIAL_N,)*3,
                    epsilon=EPSILON, mu=MU, cfl=CFL, end_time=T_END, pml_cells=1,
                    pml_type=PML_TYPE)
    print('Dipole grid: FFT of p_dot(t); phase distance L=RADIUS.', flush=True)
    plan = fdtd_3d.configure_grid(
        settings, waveform_function=current_waveform, pulse_duration=PULSE_DURATION,
        phase_tol_deg=PHASE_TOL_DEG, propagation_distance=RADIUS,
        pml_length=PML_LENGTH, apply=False)
    count = 2*((int(plan['cells'][0])+1)//2)
    plan.update(cells=(count,)*3, spacing=2*half_width/count,
                pml_cells=fdtd_3d.pml_length_to_cells(PML_LENGTH, settings['bounds'], (count,)*3),
                energy_fraction=freq.ENERGY_FRACTION)
    print(f"Final even grid: cells={plan['cells']}; h={plan['spacing']:.8g}; "
          f"{PML_TYPE.upper()} cells={plan['pml_cells']}", flush=True)
    return plan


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
                n_theta=N_THETA, n_phi=N_PHI, time_steps=None, *, record_probe=True):
    """Run the actual solver; return sphere histories, probe and surface norms.

    Only the sphere/probe histories are retained, not full 3D time histories.
    H is time-aligned by yee_solver. Each component is interpolated from its
    own Yee positions. Exact fields are used ONLY for comparison, never to
    supply the numerical sphere values or overwrite evolved fields.
    time_steps can fix identical times when moving walls at fixed spacing.
    grid_n=None selects the shared phase-based grid; an integer is an explicit
    override for convergence studies. Saved grid_config_* records the plan.
    """
    return _record_dipole_surfaces(grid_n, half_width, [(n_theta, n_phi)],
                                   time_steps, record_probe, scratch=None)[0]


def record_fdtd_samplings(grid_n, half_width, angular_counts, directory):
    """Save several sphere samplings of one dipole solve, returning NPZ paths.

    Each entry is an integer m for an m by m sphere or a (n_theta,n_phi) pair.
    Both fields are float64 (steps+1,n_theta*n_phi,3) at the saved times;
    the transient histories are staged on disk. Each archive includes all
    geometry, pulse, medium and boundary data needed for observer replay.
    """
    angular_grids = []
    for count in angular_counts:
        shape = (count, count) if isinstance(count, (int, np.integer)) else tuple(count)
        if len(shape) != 2 or shape in angular_grids:
            raise ValueError("Provide distinct angular grids as m or (n_theta,n_phi).")
        angular_grids.append(shape)
    if not angular_grids:
        raise ValueError("At least one angular grid is required.")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory, prefix=".recording-") as scratch:
        surfaces = _record_dipole_surfaces(grid_n, half_width, angular_grids,
                                           time_steps=None, record_probe=False, scratch=Path(scratch))
        return [save_surface(surface, directory) for surface in surfaces]


def _record_dipole_surfaces(grid_n, half_width, angular_grids, time_steps, record_probe, scratch):
    """Collect every requested sphere in the same Yee callback."""
    plan = configure_grid(half_width) if grid_n is None else None
    if plan is not None:
        grid_n = plan['cells'][0]
    if not isinstance(grid_n, (int, np.integer)) or grid_n < 4:
        raise ValueError("GRID_N must be an integer >= 4.")
    if not np.isfinite([half_width, EPSILON, MU, PML_LENGTH, PULSE_DURATION, RADIUS, T_END]).all() or min(
            half_width, EPSILON, MU, PML_LENGTH, PULSE_DURATION, RADIUS, T_END) <= 0:
        raise ValueError("Lengths, material constants and durations must be positive.")
    if not 0 < CFL <= 1:
        raise ValueError("Require 0<CFL<=1.")
    center, point = np.asarray(CENTER, dtype=float), np.asarray(POINT, dtype=float)
    h = 2*half_width/grid_n
    c = 1/np.sqrt(EPSILON*MU)
    pml_cells = int(np.ceil(PML_LENGTH/h))
    b = half_width-pml_cells*h
    # The deposited source and the interpolation stencil each extend at most one cell diagonal.
    if RADIUS <= 2*np.sqrt(3)*h or np.max(np.abs(center))+RADIUS+np.sqrt(3)*h >= b:
        raise ValueError("Refine grid or enlarge box: sphere/stencils need clearance from source and PML.")
    if record_probe:
        if np.linalg.norm(point-center) <= RADIUS or np.max(np.abs(point))+h >= b:
            raise ValueError("POINT must be outside sphere and more than one cell inside PML.")
        if T_END < PULSE_DURATION+(np.linalg.norm(point-center)+2*RADIUS)/c:
            raise ValueError("Increase T_END to cover all delayed sphere contributions.")
    if time_steps is None:
        time_steps = int(np.ceil(T_END/(CFL*h/(c*np.sqrt(3)))))
    if not isinstance(time_steps, (int, np.integer)) or time_steps < 2:
        raise ValueError("time_steps must be an integer >= 2.")
    dt = T_END/time_steps

    nodes = np.linspace(-half_width, half_width, grid_n+1)
    centers = (nodes[:-1]+nodes[1:])/2
    e_axes = ((centers, nodes, nodes), (nodes, centers, nodes), (nodes, nodes, centers))
    h_axes = ((nodes, centers, centers), (centers, nodes, centers), (centers, centers, nodes))
    # Import locally: sphere_error_analysis also uses this module's dipole current.
    from sphere_error_analysis import sphere_quadrature
    surfaces, samplers = [], []
    times = np.empty(time_steps + 1)
    for n_theta, n_phi in angular_grids:
        points, normals, weights = sphere_quadrature(RADIUS, center, n_theta, n_phi)
        surface = dict(center=center, radius=RADIUS, points=points, normals=normals,
                       weights=weights, epsilon=EPSILON, mu=MU, n_theta=n_theta, n_phi=n_phi,
                       times=times)
        sample_points = np.vstack((points, point)) if record_probe else points
        component_samplers = {}
        shape = (len(times), len(points), 3)
        for key, label, axes in (("electric", "E", e_axes), ("magnetic", "H", h_axes)):
            component_samplers[key] = [trilinear_sampler(axis, sample_points) for axis in axes]
            if scratch is None:
                surface[key] = np.empty(shape, dtype=np.float64)
                surface["probe_" + key] = np.empty((len(times), 3)) if record_probe else np.empty(0)
                surface["surface_absolute_" + label] = np.empty(len(times))
                surface["surface_reference_norm_" + label] = np.empty(len(times))
            else:
                stage = scratch / f"{n_theta}x{n_phi}_{key}.bin"
                surface[key] = np.memmap(stage, mode="w+", dtype=np.float64, shape=shape)
        surfaces.append(surface)
        samplers.append(component_samplers)

    frame = 0
    def record(time, electric, unused_centers, magnetic):
        nonlocal frame
        times[frame] = time
        for surface, component_samplers in zip(surfaces, samplers):
            for key, fields in (("electric", electric), ("magnetic", magnetic)):
                for component, (field, sample) in enumerate(zip(fields, component_samplers[key])):
                    values = sample(field)
                    if record_probe:
                        surface["probe_" + key][frame, component] = values[-1]
                        values = values[:-1]
                    surface[key][frame, :, component] = values
            if scratch is None:
                exact_E, exact_H = exact_fields(surface["points"], [time])
                weights = surface["weights"][:, None]
                for key, label, exact in (("electric", "E", exact_E[0]), ("magnetic", "H", exact_H[0])):
                    error = surface[key][frame] - exact
                    surface["surface_absolute_" + label][frame] = np.sqrt(np.sum(weights * error**2))
                    surface["surface_reference_norm_" + label][frame] = np.sqrt(np.sum(weights * exact**2))
        frame += 1

    def current(x, y, z, time):
        return dipole_current(x, y, z, time, h, dt)

    print(f"FDTD: {grid_n}^3, box=[{-half_width:g},{half_width:g}]^3, h={h:g}, dt={dt:.6g}", flush=True)
    sampling = ", ".join(f"{m}x{n}" for m, n in angular_grids)
    print(f"{PML_TYPE.upper()} length={pml_cells*h:g}; sphere R={RADIUS:g}, sampling {sampling}", flush=True)
    result = timed_solve("Dipole FDTD", bounds=[(-half_width, half_width)]*3,
                         cells=(grid_n,)*3, end_time=T_END, time_steps=time_steps, cfl=CFL,
                         epsilon=EPSILON, mu=MU, current_density=current,
                         pml_cells=pml_cells, pml_order=PML_ORDER, pml_reflection=PML_REFLECTION,
                         pml_type=PML_TYPE, cpml_kappa_max=CPML_KAPPA_MAX,
                         cpml_alpha_max=CPML_ALPHA_MAX,
                         on_frame=record, frame_every=1)
    if frame != len(times):
        raise RuntimeError(f"Recorded {frame} of {len(times)} expected Yee snapshots.")
    metadata = dict(grid_n=grid_n, half_width=half_width, h=h, dt=result["dt"],
                   steps=result["steps"], pml_cells=pml_cells, pml_length=pml_cells*h,
                   wall_seconds=result["performance"]["wall_seconds"],
                   moment=np.asarray(P0), pulse_duration=PULSE_DURATION,
                   cfl=CFL, pml_order=PML_ORDER, pml_reflection=PML_REFLECTION)
    metadata.update(pml_type=result["pml"]["type"],
                   cpml_kappa_max=result["pml"].get("kappa_max", 1.),
                   cpml_alpha_max=result["pml"].get("alpha_max", 0.))
    if plan is not None:
        metadata.update({'grid_config_'+key: value for key, value in plan.items()})
    for surface in surfaces:
        surface.update(metadata)
    return surfaces


def save_surface(surface, directory):
    """Atomically save all sphere histories and run metadata in one compressed NPZ."""
    import tempfile
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (f"sphere_N{int(surface['grid_n'])}_"
                        f"theta{int(surface['n_theta'])}_phi{int(surface['n_phi'])}.npz")
    with tempfile.NamedTemporaryFile(dir=directory, suffix=".npz", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            np.savez_compressed(stream, **surface)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    print(f"Saved sphere histories: {path}", flush=True)
    return path


def load_surface(path):
    """Load saved arrays without pickle; E/H have shape (Nt,N_theta*N_phi,3)."""
    with np.load(path, allow_pickle=False) as data:
        surface = {key: data[key] for key in data.files}
    required = {"times", "points", "normals", "weights", "electric", "magnetic",
                "center", "radius", "epsilon", "mu", "moment", "pulse_duration",
                "grid_n", "h", "dt", "pml_length", "n_theta", "n_phi"}
    missing = required - surface.keys()
    if missing:
        raise ValueError(f"Missing sphere data in {path}: {', '.join(sorted(missing))}")
    # Archives created before CPML used Jin's PML. Never relabel them as CPML.
    surface.setdefault("pml_type", np.asarray("pml" if float(surface["pml_length"]) > 0 else "pec"))
    surface.setdefault("cpml_kappa_max", np.asarray(1.))
    surface.setdefault("cpml_alpha_max", np.asarray(0.))
    return surface


def boundary_signature(surface):
    """Identify the saved absorber; older positive-thickness records used Jin PML."""
    method = str(surface.get("pml_type", "pml" if float(surface.get("pml_length", 0)) > 0 else "pec"))
    if method == "cpml":
        return method, float(surface["cpml_kappa_max"]), float(surface["cpml_alpha_max"])
    return (method,)


def validate_surface_boundaries(paths):
    """Return the common saved absorber signature, or None for an empty list."""
    signatures = []
    for path in paths:
        with np.load(path, allow_pickle=False) as data:
            metadata = {key: data[key] for key in
                        ("pml_type", "pml_length", "cpml_kappa_max", "cpml_alpha_max") if key in data}
        signatures.append(boundary_signature(metadata))
    if signatures and any(item != signatures[0] for item in signatures):
        raise ValueError("Refinement files use different absorbers or CPML parameters: "
                         f"{signatures}. Use one boundary method for the whole refinement study.")
    return signatures[0] if signatures else None


def run_check(grid_n=GRID_N, half_width=BOX_HALF_WIDTH,
              n_theta=N_THETA, n_phi=N_PHI, time_steps=None, *, surface=None):
    """Return exact/probe/reconstructed point fields and all three error curves.

    Each test uses D(t)=|F_num-F_exact| and A(t)=|F_exact| at the same time.
    Sphere uses area-weighted L2 norms; probe/reconstruction use vector norms.
    Peak-normalized curve: D(t)/max_t A(t).
    Relative time-L2: sqrt(sum_t D(t)**2 / sum_t A(t)**2); common dt cancels.
    Includes source deposition, FDTD, E/H interpolation and PML errors;
    reconstruction additionally includes quadrature and delay/derivative errors.
    """
    if surface is None:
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
                  pulse_duration=PULSE_DURATION,
                  pml_order=PML_ORDER, pml_reflection=PML_REFLECTION, cfl=CFL)
    result.update({key: surface[key] for key in
                   ("pml_type", "cpml_kappa_max", "cpml_alpha_max") if key in surface})
    result.update({key: surface[key] for key in ("n_theta", "n_phi") if key in surface})
    result.update({key: value for key, value in surface.items() if key.startswith('grid_config_')})
    return result


def check_far_field(surface, point=FAR_POINT):
    """Compare reconstructed and exact fields far outside the small FDTD box.

    Shift output times by (|point-center|-R)/c, the sphere travel-time bound. Thus every requested retarded
    time is <= the final recorded sphere time; negative times have zero field.
    Require the window to contain the entire exact dipole pulse [r/c,r/c+Ts].
    No far-zone approximation: compare the full dipole E/H including near terms.
    """
    point = np.asarray(point, dtype=float)
    center = np.asarray(surface['center'], dtype=float)
    moment = np.asarray(surface.get('moment', P0), dtype=float)
    duration = float(surface.get('pulse_duration', PULSE_DURATION))
    c = 1/np.sqrt(float(surface['epsilon'])*float(surface['mu']))
    distance = np.linalg.norm(point-center)
    delay = (np.linalg.norm(point-surface['center'])-float(surface['radius']))/c
    times = surface['times'] + delay
    if times[0] > distance/c or times[-1] < distance/c + duration:
        raise ValueError('Increase T_END: far-field window must cover the full exact pulse.')
    result = import_module('near-to-far-field').reconstruct_fields(surface, point, times=times)
    exact_E, exact_H = dipole_fields(
        [point], times, epsilon=float(surface['epsilon']), mu=float(surface['mu']),
        center=center, p0=moment, duration=duration)
    for key, label, exact in (('electric','E',exact_E[:,0]), ('magnetic','H',exact_H[:,0])):
        result['reference_'+key] = exact
        norm = np.linalg.norm(exact, axis=1)
        error = np.linalg.norm(result[key]-exact, axis=1)
        result['absolute_'+label] = error
        result['reference_norm_'+label] = norm
        result['peak_normalized_'+label] = error/norm.max() if norm.max()>0 else np.full_like(error,np.nan)
        intervals = np.diff(times)
        denominator = np.sum(intervals*(norm[:-1]**2+norm[1:]**2)/2)
        numerator = np.sum(intervals*(error[:-1]**2+error[1:]**2)/2)
        result['relative_time_l2_'+label] = np.sqrt(numerator/denominator) if denominator>0 else np.nan
    result.update(grid_n=surface['grid_n'], h=surface['h'], dt=surface['dt'],
                  radius=surface['radius'], center=center, moment=moment,
                  pulse_duration=duration, distance=distance, time_shift=delay)
    result.update({key: surface[key] for key in
                   ("pml_type", "cpml_kappa_max", "cpml_alpha_max") if key in surface})
    result.update({key: surface[key] for key in ("n_theta", "n_phi") if key in surface})
    result.update({key: value for key, value in surface.items() if key.startswith('grid_config_')})
    print(f'Observer={point}; d={distance:.6g}; d/R={distance/surface["radius"]:.3f}; '
          f'observation window=[{times[0]:.6g}, {times[-1]:.6g}]', flush=True)
    return result


def main(output_dir=None):
    """Compare the reconstructed far field with exact dipole fields."""
    surface = record_fdtd(GRID_N, BOX_HALF_WIDTH, N_THETA, N_PHI, record_probe=False)
    far_dir = (Path(__file__).resolve().parents[1] / "outputs" / "fdtd_dipole" / "far_field"
               if output_dir is None else Path(output_dir))
    far_dir.mkdir(parents=True, exist_ok=True)
    save_surface(surface, far_dir / "surfaces")
    far = check_far_field(surface, FAR_POINT)
    np.savez(far_dir/'far_field_validation.npz', **far)
    print(f"Far reconstruction vs exact: E={far['relative_time_l2_E']:.6%}, "
          f"H={far['relative_time_l2_H']:.6%}")
    print(save_dipole_comparison(far, far_dir))
    print(save_reconstruction_error(far, far_dir, reference_label='Exact'))
    return far


def medium_label(result):
    epsilon, mu = float(result["epsilon"]), float(result["mu"])
    if epsilon == mu:
        return rf"$\varepsilon=\mu={epsilon:g}$ on $\mathbb{{R}}^3$"
    return rf"$\varepsilon={epsilon:g},\ \mu={mu:g}$ on $\mathbb{{R}}^3$"


def plot_refinement(results, output_dir):
    """Plot saved refinement results with separate scales for the pulse and the residual tail."""
    import matplotlib.pyplot as plt
    from figure_style import COLORS, SCIENTIFIC_STYLE, save_figure

    first = results[0]
    pulse_end = float(first["pulse_duration"])
    sampling = [sphere_sampling_label(result, show_total=False) for result in results]
    common_sampling = all(label == sampling[0] for label in sampling)
    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, 2, figsize=(9, 5.4), sharex="row",
                                 sharey="row", layout="constrained")
        for i, result in enumerate(results):
            arrival = result["distance"] * np.sqrt(result["epsilon"] * result["mu"])
            time = result["times"] - arrival
            tail = time >= pulse_end + TAIL_DELAY
            legend_label = rf"$N={int(result['grid_n'])}$"
            if not common_sampling:
                legend_label += " | " + (sampling[i] or "Sphere sampling unavailable")
            for column, field in enumerate(("E", "H")):
                error = 100 * result["peak_normalized_" + field]
                style = dict(color=COLORS[i % len(COLORS)],
                             linestyle=("-", "--", ":")[i % 3],
                             label=legend_label)
                pulse = (time >= -0.05) & (time <= pulse_end + 0.05)
                axes[0, column].plot(time[pulse], error[pulse], **style)
                axes[1, column].plot(time[tail] - pulse_end, error[tail], **style)
        for column, field in enumerate(("E", "H")):
            overview, tail_ax = axes[:, column]
            overview.axvline(pulse_end, color="gray", lw=.8, label="Exact pulse ends")
            overview.set(title=rf"$\mathbf{{{field}}}$", xlabel="Time since arrival", ylim=(0, None))
            tail_ax.set(xlabel="Time after pulse", ylim=(0, None), xlim=(TAIL_DELAY, None))
            for ax in (overview, tail_ax):
                ax.grid(axis="y")
        axes[0, 0].set_ylabel("Pulse error (%)")
        axes[1, 0].set_ylabel("Residual amplitude (%)")
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=4 if common_sampling else 2)
        point = ",".join(f"{value:g}" for value in first["point"])
        details = [rf"$\mathbf{{x}}_{{\rm obs}}=({point})$", medium_label(first), boundary_label(first)]
        if common_sampling and sampling[0]:
            details.append(sampling[0])
        fig.suptitle("Reconstruction error during and after the pulse\n" + "    ".join(details))
        paths = save_figure(fig, Path(output_dir) / "refinement.pdf", show_material=False)
        plt.close(fig)
    return paths


def estimate_order(spacings, errors):
    """Fit log(error) = log(C) + p log(h) over the entire refinement sweep."""
    h = np.asarray(spacings, dtype=float)
    error = np.asarray(errors, dtype=float)
    if h.size < 2 or np.unique(h).size != h.size:
        return np.nan
    if not (np.all(np.isfinite(h) & (h > 0)) and np.all(np.isfinite(error) & (error > 0))):
        return np.nan
    return float(np.polyfit(np.log(h), np.log(error), 1)[0])


def random_directions(count, seed):
    """Draw reproducible unit vectors uniformly in solid angle."""
    vectors = np.random.default_rng(seed).standard_normal((count, 3))
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def plot_direction_errors(results_by_point, directions, output_dir, *, random_seed=None):
    """Plot errors against N, label unit directions, and save fitted orders."""
    import matplotlib.pyplot as plt
    from figure_style import COLORS, SCIENTIFIC_STYLE, save_figure

    first = results_by_point[0][0]
    order_rows = []
    legend_labels = []
    with plt.rc_context(SCIENTIFIC_STYLE):
        legend_rows = (len(directions) + 2) // 3
        fig, axes = plt.subplots(1, 2, figsize=(8, 3.8 + 0.55 * (legend_rows - 1)), sharey=True,
                                 layout="constrained")
        for i, (direction, results) in enumerate(zip(directions, results_by_point)):
            counts = [result["grid_n"] for result in results]
            spacings = [result["h"] for result in results]
            unit_direction = np.asarray(direction) / np.linalg.norm(direction)
            label = "(" + ", ".join(f"{v:.3f}" for v in unit_direction) + ")"
            orders = []
            for ax, field in zip(axes, ("E", "H")):
                errors = np.array([result["relative_time_l2_" + field] for result in results])
                orders.append(estimate_order(spacings, errors))
                ax.plot(counts, 100 * errors, color=COLORS[i % len(COLORS)],
                        marker=("o", "s", "^")[i % 3], linestyle=("-", "--", ":")[i % 3],
                        markerfacecolor="none", label=label)
            p_e, p_h = [f"{p:.2f}" if np.isfinite(p) else "n/a" for p in orders]
            legend_labels.append(f"{label}\n" + rf"$p_E={p_e},\ p_H={p_h}$")
            print(f"Far-field order {label}: p_E={p_e}, p_H={p_h}")
            order_rows.append([*direction, min(counts), max(counts), len(counts), *orders])
        for ax, field in zip(axes, ("E", "H")):
            ax.set(title=rf"$\mathbf{{{field}}}$", xlabel=r"$N$",
                   xticks=counts, ylim=(0, None))
            ax.grid(axis="y")
        axes[0].set_ylabel(r"Relative time-$L^2$ error (%)")
        fig.legend(axes[0].lines, legend_labels, loc="outside lower center",
                   ncol=min(3, len(directions)), title="Observation direction")
        details = [medium_label(first), sphere_sampling_label(first, show_total=False), boundary_label(first)]
        title = "Far-field convergence along observation directions"
        if random_seed is not None:
            title = "Far-field convergence along random directions"
            details.append(f"seed {random_seed}")
        fig.suptitle(title + "\n"
                     + "    ".join(filter(None, details)), fontsize=13)
        paths = save_figure(fig, output_dir / "direction_errors.pdf", show_material=False)
        plt.close(fig)
    np.savetxt(output_dir / "direction_orders.csv", order_rows, delimiter=",", comments="",
               header="dir_x,dir_y,dir_z,N_coarsest,N_finest,n_grids,p_E,p_H",
               fmt=["%.12g"] * 3 + ["%d"] * 3 + ["%.12g"] * 2)
    return paths


def refinement_grid_counts():
    """Return cells per axis after adding the refinement offsets to the base grid."""
    base_count = configure_grid(BOX_HALF_WIDTH)["cells"][0] if GRID_N is None else GRID_N
    return [base_count + offset for offset in REFINEMENT_CELL_OFFSETS]


def refinement_output_dir():
    """Choose the observer-study directory for the configured absorbing boundary."""
    from plot_dipole_observer_sweep import study_output_dir
    return study_output_dir(PML_TYPE)


def run_angular_study(output_dir=None, *, distances=None):
    """Record all angular histories together on every Yee grid, then compare at max(N)."""
    from dipole_angular_comparison import compare_angular_surfaces

    counts = sorted(refinement_grid_counts())
    output = (refinement_output_dir().parent / f"dipole_angular_sweep_{PML_TYPE}"
              if output_dir is None else Path(output_dir))
    surfaces = output / "surfaces"
    surfaces.mkdir(parents=True, exist_ok=True)
    print(f"Angular study: Yee grids {counts}; sphere samplings {ANGULAR_SAMPLINGS}; "
          f"comparison at N={counts[-1]}", flush=True)
    for count in counts:
        target = surfaces / f"N{count}"
        paths = [target / f"sphere_N{count}_theta{m}_phi{m}.npz" for m in ANGULAR_SAMPLINGS]
        if target.exists():
            if not all(path.is_file() for path in paths):
                raise ValueError(f"Incomplete archive set at {target}. Choose another --output-dir.")
            # A resumed study must use the same physical problem and discretization.
            h = 2 * BOX_HALF_WIDTH / count
            steps = int(np.ceil(T_END / (CFL*h*np.sqrt(EPSILON*MU)/np.sqrt(3))))
            expected = dict(grid_n=count, center=CENTER, moment=P0, epsilon=EPSILON, mu=MU,
                            radius=RADIUS, half_width=BOX_HALF_WIDTH, pulse_duration=PULSE_DURATION,
                            cfl=CFL, steps=steps, dt=T_END/steps, pml_order=PML_ORDER,
                            pml_cells=int(np.ceil(PML_LENGTH/h)), pml_reflection=PML_REFLECTION)
            signature = (PML_TYPE, CPML_KAPPA_MAX, CPML_ALPHA_MAX) if PML_TYPE == "cpml" else (PML_TYPE,)
            if validate_surface_boundaries(paths) != signature:
                raise ValueError(f"Absorber differs at {target}. Choose another --output-dir.")
            for m, path in zip(ANGULAR_SAMPLINGS, paths):
                with np.load(path, allow_pickle=False) as saved:
                    for name, value in dict(expected, n_theta=m, n_phi=m).items():
                        if not np.allclose(saved[name], value, rtol=1e-12, atol=0):
                            raise ValueError(f"{name} differs in {path}. Choose another --output-dir.")
            print(f"Reusing recorded angular grids at {target}", flush=True)
            continue
        # Publish the three files together so an interruption cannot mix two solves.
        with TemporaryDirectory(prefix=f".N{count}-", dir=surfaces) as scratch:
            batch = Path(scratch) / f"N{count}"
            record_fdtd_samplings(count, BOX_HALF_WIDTH, ANGULAR_SAMPLINGS, batch)
            batch.rename(target)
        print(f"Completed sphere archives: {target}", flush=True)
    return compare_angular_surfaces(paths, output / f"finest_N{counts[-1]}", distances=distances)


def run_refinement(output_dir=None, *, surface_files=None):
    """Compare far fields from new solves or previously saved sphere files."""
    paths = [Path(path) for path in surface_files] if surface_files else []
    if paths:
        validate_surface_boundaries(paths)
        with np.load(paths[0], allow_pickle=False) as data:
            center, radius = np.asarray(data["center"]), float(data["radius"])
        runs = paths
    else:
        runs = refinement_grid_counts()
        center, radius = np.asarray(CENTER, dtype=float), RADIUS
    if output_dir is None:
        output_dir = Path(__file__).resolve().parents[1] / "outputs/fdtd_dipole/far_grid_refinement"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    primary = np.asarray(FAR_POINT, dtype=float)
    offset = primary - center
    distance = np.linalg.norm(offset)
    if not np.isfinite(distance) or distance <= radius:
        raise ValueError("FAR_POINT must be finite and outside the sampling sphere.")
    points = [primary]
    directions = [offset / np.max(np.abs(offset))]
    fixed_count = 1 + len(EXTRA_DIRECTIONS)
    added = random_directions(RANDOM_DIRECTION_COUNT, RANDOM_DIRECTION_SEED)
    for direction in (*EXTRA_DIRECTIONS, *added):
        direction = np.asarray(direction, dtype=float)
        length = np.linalg.norm(direction)
        if direction.shape != (3,) or not np.isfinite(length) or length == 0:
            raise ValueError("Each observation direction must be a finite nonzero 3-vector.")
        points.append(center + distance * direction / length)
        directions.append(direction)

    results_by_point = [[] for _ in points]
    direction_rows = []
    reference_setup = None
    for item in runs:
        if paths:
            surface = load_surface(item)
        else:
            surface = record_fdtd(item, BOX_HALF_WIDTH, REFINEMENT_N_THETA,
                                  REFINEMENT_N_PHI, record_probe=False)
            save_surface(surface, output_dir / "surfaces")
        count = int(surface["grid_n"])
        setup = {key: surface[key] for key in
                 ("center", "radius", "epsilon", "mu", "moment", "pulse_duration")}
        if reference_setup is None:
            reference_setup = setup
        for key in setup:
            np.testing.assert_allclose(setup[key], reference_setup[key],
                                       err_msg=f"Different {key} across sphere files.")
        pml_length = surface["pml_length"]
        grid_rows = []
        for point, history in zip(points, results_by_point):
            result = check_far_field(surface, point)
            history.append(result)
            print(f"N={count}, relative time-L2: E={result['relative_time_l2_E']:.4%}, "
                  f"H={result['relative_time_l2_H']:.4%}", flush=True)
            grid_rows.append([count, result["h"], *point,
                              result["relative_time_l2_E"], result["relative_time_l2_H"]])
        direction_rows.append(grid_rows)
        del surface
        # Keep the original waveform files and tail analysis at FAR_POINT.
        result = results_by_point[0][-1]
        np.savez(output_dir / f"N{count}.npz", **result, pml_length=pml_length)
        arrival = result["distance"] * np.sqrt(result["epsilon"] * result["mu"])
        time = result["times"] - arrival
        tail = time >= float(result["pulse_duration"]) + TAIL_DELAY
        if not np.any(tail):
            raise ValueError("Increase T_END to cover the tail measurement window.")
        row = [count, result["h"], result["dt"], pml_length]
        for field in ("E", "H"):
            error = result["peak_normalized_" + field]
            row.extend((result["relative_time_l2_" + field], error[tail].max()))
        rows.append(row)
    plot_refinement(results_by_point[0], output_dir)
    groups = [(slice(None), output_dir, None),
              (slice(0, fixed_count), output_dir / "prescribed_directions", None)]
    if len(added):
        random_dir = output_dir / f"random_seed{RANDOM_DIRECTION_SEED}_n{len(added)}"
        groups.append((slice(fixed_count, None), random_dir, RANDOM_DIRECTION_SEED))
    for observers, directory, seed in groups:
        directory.mkdir(parents=True, exist_ok=True)
        plot_direction_errors(results_by_point[observers], directions[observers], directory,
                              random_seed=seed)
        errors = np.asarray(direction_rows)[:, observers, :].reshape(-1, 7)
        np.savetxt(directory / "direction_errors.csv", errors, delimiter=",", comments="",
                   header="N,h,x,y,z,L2_E,L2_H")
    # Keep previously shared all_directions paths pointing to the same results.
    import shutil
    combined_dir = output_dir / "all_directions"
    combined_dir.mkdir(parents=True, exist_ok=True)
    for name in ("direction_errors.pdf", "direction_errors.png",
                 "direction_errors.csv", "direction_orders.csv"):
        shutil.copy2(output_dir / name, combined_dir / name)
    np.savetxt(output_dir / "errors.csv", rows, delimiter=",", comments="",
               header="N,h,dt,pml_length,L2_E,tail_peak_E,L2_H,tail_peak_H")
    print(f"Saved grid refinement results to {output_dir}")
    print(f"Saved all {len(points)} directions to {output_dir / 'direction_errors.pdf'}")
    return rows


def cli(argv=None):
    """Select the angular experiment by default, or replay supplied sphere archives."""
    import argparse
    from dipole_observer_sweep import run_observer_sweep
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--surface-files", nargs="+", type=Path,
                        help="reuse saved sphere histories for exterior reconstruction")
    studies = parser.add_mutually_exclusive_group()
    studies.add_argument("--angular-study", action="store_true",
                         help="record all configured sphere samplings at every N (default)")
    studies.add_argument("--spatial-study", action="store_true",
                         help="compare all Yee grid sizes at a fixed sphere sampling")
    parser.add_argument("--output-dir", type=Path, help="directory for reconstruction results")
    parser.add_argument("--distances", nargs="+", type=float, help="observer radii from the source center")
    args = parser.parse_args(argv)
    if args.angular_study and args.surface_files:
        parser.error("--angular-study resumes from its --output-dir; omit --surface-files")
    if args.spatial_study or args.surface_files:
        run_observer_sweep(args.output_dir, surface_files=args.surface_files, distances=args.distances)
    else:
        run_angular_study(args.output_dir, distances=args.distances)


if __name__ == "__main__":
    cli()
