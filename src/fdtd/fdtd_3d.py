"""Example: set parameters, define a current, solve, and save PNG/GIF.

Equations solved (stationary isotropic epsilon(x,y,z), mu(x,y,z); normalized units):
    epsilon * dE/dt = curl(H) - J
    mu      * dH/dt = -curl(E)
    drho/dt        = -div(J)
Initial E=H=rho=0; tangential E=0 on the six PEC walls.

Edit epsilon, mu and custom_current below to define the medium and source.
Start with J = amplitude * spatial_shape * time_waveform * direction.
For other simulations, call yee_solver.solve directly.
"""

from pathlib import Path
import numpy as np
import yee_solver
from run_metrics import timed_solve, timed_call, print_progress
from plot_fields import sample_fields, save_results



## PML_length to PML_CELLS conversion: PML_length = PML_CELLS * d, where d is the cell size.
def pml_length_to_cells(pml_length, bounds, cells):
    """Convert a physical PML length to a number of grid cells.

    Inputs: pml_length is a positive float; bounds is ((x_min,x_max),...);
            cells is (NX,NY,NZ). Returns an integer PML_CELLS >= 0.
    """
    if pml_length <= 0:
        raise ValueError("PML length must be positive.")
    if len(bounds) != 3 or len(cells) != 3:
        raise ValueError("Bounds and cells must have three dimensions.")
    d = [(b[1] - b[0]) / n for b, n in zip(bounds, cells)] #  cell sizes in x,y,z
    min_d = min(d)
    pml_cells = int(np.ceil(pml_length / min_d)) # determine the number of cells needed for the PML length, use ceil to round up to the nearest whole cell
    if pml_cells * 2 >= min(cells):
        raise ValueError("PML length too large for the grid; reduce it.")
    return pml_cells


# ===== 1. Parameters ===== # very important!

# Normalized length and time. Edit epsilon(x,y,z) and mu(x,y,z) below.
# Local wave speed c=1/sqrt(epsilon*mu). No conversion to seconds or nanoseconds.
X_RANGE = (-1.0, 1.0)
Y_RANGE = (-1.0, 1.0)
Z_RANGE = (-1.0, 1.0)
AUTO_GRID = True         # main() selects cells from the spectral/phase criterion.
NX, NY, NZ = 60, 60, 60  # Initial sampling/minimum cells; actual cells if AUTO_GRID=False.
# PROPAGATION_DISTANCE and FFT sampling settings. Supports a cubic box.  
# It updates NX,NY,NZ and PML_CELLS in memory, without rewriting this file.
T_END =2
CFL = 0.95              # Stability fraction: 0 < CFL <= 1.

REFERENCE_HALF_WIDTH = 1.5 # the reference run uses a larger box to avoid reflections from the PEC walls. BIGGER BOX





# PML occupies these outer cells INSIDE the box; the outer wall stays PEC.
# Keep the current source inside [min+PML_CELLS*d, max-PML_CELLS*d].
USE_PML =True             # False reproduces the original PEC-only solver.
PML_TYPE = "cpml"         # "cpml" (default) or "pml" (original Jin auxiliary-field method).
CPML_KAPPA_MAX = 1.0      # >=1; increase to try additional real coordinate stretching.
CPML_ALPHA_MAX = 0.05     # >=0, same units as electric PML sigma; graded down toward the wall.
PML_length = 0.4             # Physical length of the PML layer.
PML_CELLS = pml_length_to_cells(PML_length, (X_RANGE, Y_RANGE, Z_RANGE), (NX, NY, NZ))
PML_ORDER = 3               # m in sigma(l) = sigma_max * (l/L)**m.
PML_TARGET_REFLECTION = 1e-12 # Theoretical normal-incidence amplitude ratio.
PML_SIGMA_MAX = None        # Optional normalized scalar or (x,y,z) override.
# None uses sigma_max = -(m+1)*ln(R0)/(2*eta*L), eta=sqrt(mu/epsilon).
# Keep the custom source outside the absorbing layers. PML does not remove static charge fields.

# Output settings.

FRAME_EVERY = 1              # Record every this many steps.
ELECTRIC_SLICE = "magnitude"  # Or "x", "y", "z" for a signed E component.
MAGNETIC_SLICE = "magnitude"  # Or "x", "y", "z" for a signed H component.
GIF_FPS = 24                 # Playback speed; does not affect the solution.

# DIY source settings.!!
CUSTOM_AMPLITUDE = 100    # J0 in normalized current-density units.
CUSTOM_CENTER = (0.0, 0.0, 0.0)
CUSTOM_RADIUS = 0.05          # Compact spatial support radius.
CUSTOM_DURATION = 1.0        # Current is zero outside [0, duration].
CUSTOM_DIRECTION = (1, -1, 1)  # Along the donut's symmetry axis (+z).
CUSTOM_FREQUENCY = 0.5       # Cycles per normalized time unit.

# ===== 2. Material functions =====
MATERIAL_SHAPES = ("sphere", "ellipsoid", "graded_ellipsoid", "ghost_face", "donut")
MATERIAL_SHAPE = "donut"
SPHERE_CENTER = (0.0, 0.0, 0.0)
SPHERE_RADIUS = 0.3
SPHERE_EPSILON = 4
DEFAULT_EPSILON = 1.0
EPSILON_SMOOTHING_SIGMA = 0.01  # Physical length; 0 keeps the sharp interface. Example: 0.02.


def ellipsoid_semiaxes():
    """Return the x, y and z semiaxes; SPHERE_RADIUS bounds the whole inclusion."""
    return SPHERE_RADIUS * np.array((1.0, 0.8, 0.6))


def epsilon(x, y, z, default=False):
    """Raw permittivity on broadcastable Yee coordinates, before Gaussian smoothing.

    The graded ellipsoid has contrast (SPHERE_EPSILON - DEFAULT_EPSILON)*(1-q/2)
    at squared ellipsoidal radius q < 1. All shapes use the same exterior value.
    The face is cut into a ball. Look from negative y with z pointing up.
    The eye and mouth openings run parallel to y and contain background material.
    """
    if default:
        return DEFAULT_EPSILON
    xb, yb, zb = SPHERE_CENTER
    dx = np.asarray(x) - xb
    dy = np.asarray(y) - yb
    dz = np.asarray(z) - zb
    if MATERIAL_SHAPE == "donut":
        # The ring lies in the xy plane. Its outer radius equals SPHERE_RADIUS.
        tube_radius = SPHERE_RADIUS / 3 
        major_radius = SPHERE_RADIUS - tube_radius
        tube_distance_sq = (np.hypot(dx, dy) - major_radius)**2 + dz**2
        q = tube_distance_sq / tube_radius**2
        contrast = SPHERE_EPSILON - DEFAULT_EPSILON
        interior = DEFAULT_EPSILON + contrast * (1.0 - 0.5 * q)
        return np.where(q < 1.0, interior, DEFAULT_EPSILON)
    if MATERIAL_SHAPE in ("ellipsoid", "graded_ellipsoid"):
        a, b, c = ellipsoid_semiaxes()
        q = (dx / a)**2 + (dy / b)**2 + (dz / c)**2
        interior = SPHERE_EPSILON
        if MATERIAL_SHAPE == "graded_ellipsoid":
            contrast = SPHERE_EPSILON - DEFAULT_EPSILON
            interior = DEFAULT_EPSILON + contrast * (1.0 - 0.5 * q)
        return np.where(q < 1.0, interior, DEFAULT_EPSILON)
    r_squared = dx**2 + dy**2 + dz**2
    head = r_squared < SPHERE_RADIUS**2
    if MATERIAL_SHAPE == "sphere":
        return np.where(head, SPHERE_EPSILON, DEFAULT_EPSILON)
    if MATERIAL_SHAPE != "ghost_face":
        raise ValueError(f"MATERIAL_SHAPE must be one of {MATERIAL_SHAPES}.")

    # Face coordinates in units of the ball radius.
    u = dx / SPHERE_RADIUS
    w = dz / SPHERE_RADIUS
    open_eye = ((u + 0.34) / 0.15)**2 + ((w - 0.27) / 0.22)**2 < 1.0
    wink_arch = 0.31 - 0.12 * ((u - 0.35) / 0.23)**2
    wink = (np.abs(u - 0.35) < 0.23) & (np.abs(w - wink_arch) < 0.065)

    smile = (u / 0.58)**2
    upper_lip = -0.13 + 0.08 * smile
    lower_lip = upper_lip - 0.43 * (1.0 - smile)
    mouth = (lower_lip < w) & (w < upper_lip)
    tongue = ((u - 0.18) / 0.17)**2 + ((w + 0.54) / 0.21)**2 < 1.0
    openings = open_eye | wink | (mouth & ~tongue)
    return np.where(head & ~openings, SPHERE_EPSILON, DEFAULT_EPSILON)


def gaussian_radius_cells(spacing):
    """Half-width of the Gaussian stencil along each axis, rounded to whole cells."""
    sigma = EPSILON_SMOOTHING_SIGMA
    if not np.isfinite(sigma) or sigma < 0:
        raise ValueError("EPSILON_SMOOTHING_SIGMA must be finite and nonnegative.")
    return np.floor(4 * sigma / np.asarray(spacing) + 0.5).astype(int)


def smoothed_epsilon(x, y, z):
    """Gaussian average of the raw epsilon values on one uniform 3D Yee component grid."""
    from scipy.ndimage import gaussian_filter

    spacing = np.array([x[1, 0, 0] - x[0, 0, 0],
                        y[0, 1, 0] - y[0, 0, 0],
                        z[0, 0, 1] - z[0, 0, 0]])
    radius = gaussian_radius_cells(spacing)
    raw = yee_solver.sample_material(epsilon, [(x, y, z)], "epsilon")[0]
    return DEFAULT_EPSILON + gaussian_filter(
        raw - DEFAULT_EPSILON, sigma=EPSILON_SMOOTHING_SIGMA / spacing,
        radius=radius, mode="constant", cval=0.0)


def mu(x, y, z):
    """Positive, real permeability, evaluated once at Hx/Hy/Hz locations.

    Spatial variation is allowed inside the physical domain; the PML
    and its interface must have one constant background value.
    """
    return 1.0


# ===== 3. Custom current =====
def current_waveform(t):
    """Temporal factor g(t), with scalar t in solver time units.

    g(t) = sin(pi*t/T) * sin(2*pi*t/T) * cos(2*pi*f*t) for 0 < t < T,
    and zero otherwise. T=CUSTOM_DURATION; f=CUSTOM_FREQUENCY.
    The envelope and finite duration also contribute to its bandwidth.
    """
    duration = CUSTOM_DURATION
    if duration <= 0:
        raise ValueError("DIY duration must be positive.")
    if not 0 < t < duration:
        return 0.0
    envelope = np.sin(np.pi * t / duration) * np.sin(2 * np.pi * t / duration)
    carrier = np.cos(2 * np.pi * CUSTOM_FREQUENCY * t)
    return envelope * carrier


def custom_current(x, y, z, t):
    """Build a localized current from a shape, waveform, and direction.

    Inputs: x,y,z are scalars or broadcastable arrays; t is a scalar.
    Returns: (Jx,Jy,Jz), arrays/scalars with the broadcast xyz shape.
    No input is modified. Reads the CUSTOM_* settings above.
    Edit the equations below to change the source model.

    Mathematical expression (r = distance from center):
        S(r) = max(1 - r^2 / R^2, 0)^2
        g(t) = current_waveform(t)
        d_hat = direction / sqrt(d_x^2 + d_y^2 + d_z^2)
        F(x,y,z) = J0 * S(r) * d_hat
        J(x,y,z,t) = F(x,y,z) * g(t)
    Direction is automatically normalized; e.g. (1,1,0) gives (1,1,0)/sqrt(2).
    Its three components must be finite and the vector must be nonzero.
    The current-density magnitude is at most abs(J0).
    R=CUSTOM_RADIUS, T=CUSTOM_DURATION, f=CUSTOM_FREQUENCY, J0=CUSTOM_AMPLITUDE.
    The current is exactly zero outside the sphere and outside [0,T].
    It can build charge; the solver updates rho from -div(J).
    """
    # 1. Read the shared strength, geometry, duration, and direction.
    amplitude = CUSTOM_AMPLITUDE
    center = CUSTOM_CENTER
    radius = CUSTOM_RADIUS
    duration = CUSTOM_DURATION
    direction = CUSTOM_DIRECTION
    if radius <= 0 or duration <= 0:
        raise ValueError("DIY radius and duration must be positive.")


    ## just normalize the direction vector to avoid overflow for large weights
    # Unit direction: d_hat = d / |d|. Strength is controlled by amplitude.
    direction = np.asarray(direction, dtype=float)
    if direction.shape != (3,) or not np.isfinite(direction).all():
        raise ValueError("DIY direction must contain three finite numbers.")
    direction_scale = np.max(np.abs(direction))
    if direction_scale == 0:
        raise ValueError("DIY direction must be nonzero; use amplitude=0 to disable.")
    direction = direction / direction_scale  # Avoid overflow for large weights.
    unit_direction = direction / np.linalg.norm(direction)

    # 2. Spatial shape: a smooth, compact profile, with no Gaussian tails.
    x0, y0, z0 = center
    r_squared = (x - x0)**2 + (y - y0)**2 + (z - z0)**2
    spatial = np.maximum(1 - r_squared / radius**2, 0.0)**2 # cut off at r=R, smooth inside.
    # Alternative: uniform inside the same sphere (a sharp boundary).
    # spatial = np.where(r_squared <= radius**2, 1.0, 0.0)


    # 3. Time dependence is shared by all spatial points and components.
    waveform = current_waveform(t)

    # 4. Assemble the three components. You can replace these independently.
    value = amplitude * spatial * waveform
    Jx = unit_direction[0] * value
    Jy = unit_direction[1] * value
    Jz = unit_direction[2] * value
    return Jx, Jy, Jz


# ===== 4. Shared setup, run, and export =====
def configure_grid(settings=None, *, waveform_function=None, pulse_duration=None,
                   phase_tol_deg=None, propagation_distance=None, pml_length=None,
                   apply=True):
    """Select and apply a cubic grid before solving; return sizing diagnostics.

    Uses the separable source J(x,t)=F(x)*g(t), positive isotropic epsilon/mu,
    and normalized solver units. Reads accuracy/FFT settings from freq.py.
    No solve or plot is performed. NX/NY/NZ provide the initial material
    sampling grid and minimum cell counts. main() calls this if AUTO_GRID;
    other callers may call it explicitly before get_simulation_settings().

    For an independent benchmark, pass solve settings (bounds, cells, epsilon,
    mu, cfl, end_time, pml_cells), its waveform and pulse duration, and apply=False.
    pml_cells>0 enables PML; pml_length is the requested physical thickness.
    Optional phase_tol_deg/distance override freq.py. apply=False returns the
    same plan without changing this module's NX/NY/NZ/PML_CELLS.

    With lambda=c_min/f_max, S=CFL*c_min/(sqrt(3)*c_max), L=distance:
      |delta_phi| ~= (pi**3/3)*(1-S**2)*(L/lambda)*(h/lambda)**2
      h_limit = lambda*sqrt(3*radians(phase_tol_deg)*lambda/(pi**3*(1-S**2)*L))
      N = max(initial counts, ceil(box_side/h_limit)); actual h = box_side/N.

    This controls leading-order propagation dispersion only, not total error,
    source/interface resolution or PML reflections. Subgrid material features
    can still be missed. Keep those features resolved on the initial grid.
    """
    import freq
    global NX, NY, NZ, PML_CELLS

    settings = get_simulation_settings() if settings is None else settings
    waveform_function = current_waveform if waveform_function is None else waveform_function
    pulse_duration = CUSTOM_DURATION if pulse_duration is None else pulse_duration
    phase_tol_deg = freq.PHASE_TOL_DEG if phase_tol_deg is None else phase_tol_deg
    distance = freq.PROPAGATION_DISTANCE if propagation_distance is None else propagation_distance
    pml_length = PML_length if pml_length is None else pml_length
    bounds = settings["bounds"]
    lengths = np.array([high - low for low, high in bounds])
    if (not np.isfinite(lengths).all() or np.any(lengths <= 0)
            or not np.allclose(lengths, lengths[0], rtol=1e-12, atol=0)):
        raise ValueError("AUTO_GRID uses a cubic box; use AUTO_GRID=False for unequal side lengths.")

    # 1. Integrate |g_hat(f)|^2 to find the retained-energy cutoff f_max.
    # Cover the full pulse, even when the requested FDTD run is shorter.
    record_end = max(settings["end_time"], pulse_duration) if freq.END_TIME is None else freq.END_TIME
    if record_end < pulse_duration:
        raise ValueError("freq.END_TIME must cover CUSTOM_DURATION for automatic grid sizing.")
    _, _, frequency, spectrum = freq.current_spectrum(
        freq.DT, record_end, waveform_function=waveform_function,
    )
    cutoff, _ = freq.energy_cutoff(frequency, spectrum, freq.ENERGY_FRACTION)
    if cutoff is None or cutoff <= 0:
        raise ValueError("No positive spectral cutoff; use a nonzero waveform or AUTO_GRID=False.")

    # 2. Sample materials, estimate h, and round N UP so actual h <= estimated h.
    # c_min sets lambda_min=c_min/f_max; c_max sets dt~CFL*h/(sqrt(3)*c_max).
    # Repeat on the proposed grid because it may reveal additional extrema.
    cells = tuple(settings["cells"])
    c_min, c_max = np.inf, 0.0
    for iteration in range(8):
        sampled_min, sampled_max = freq.material_speed_bounds(
            settings["epsilon"], settings["mu"], bounds, cells)
        c_min = min(c_min, sampled_min)
        c_max = max(c_max, sampled_max)
        h_limit = freq.estimate_grid_spacing(
            cutoff, phase_tol_deg, distance, c_min, c_max, settings["cfl"],
        )
        count = max(max(cells), int(np.ceil(lengths[0] / h_limit)))
        next_cells = (count, count, count)
        if next_cells == cells:
            break
        cells = next_cells
    else:
        raise ValueError("Material/grid estimate did not settle after 8 passes; check material resolution.")

    # 3. Recompute absorbing-layer cell count from the requested physical length.
    # Commit the new settings only after all calculations/validation succeed.
    pml_cells = pml_length_to_cells(pml_length, bounds, cells) if settings["pml_cells"] else 0
    if apply:
        NX, NY, NZ = cells
        PML_CELLS = pml_cells
    spacing = lengths[0] / cells[0]
    print(f"Auto grid: retained energy={100*freq.ENERGY_FRACTION:g}%, f_max={cutoff:.6g}")
    print(f"Speed bounds: [{c_min:.6g}, {c_max:.6g}]; lambda_min={c_min/cutoff:.6g}")
    print(f"Phase tolerance={phase_tol_deg:g} deg over L={distance:g}")
    print(f"h_limit={h_limit:.8g}; actual h={spacing:.8g}; cells={cells}")
    if pml_cells:
        absorber = settings.get("pml_type", "cpml").upper()
        print(f"{absorber}: {pml_cells} cells, actual thickness={pml_cells*spacing:.8g}")
    return dict(cutoff=cutoff, c_min=c_min, c_max=c_max, h_limit=h_limit,
                spacing=spacing, cells=cells, pml_cells=pml_cells,
                phase_tol_deg=phase_tol_deg, propagation_distance=distance)


def get_simulation_settings():
    """Return current solve keyword arguments for both run and analysis.

    Includes bounds, cells, end_time, CFL, active current callable,
    frame stride, material functions, and PML parameters. Reads the module
    settings at call time; does not solve, draw, or change any settings.
    """
    return dict(
        bounds=(X_RANGE, Y_RANGE, Z_RANGE),
        cells=(NX, NY, NZ),
        end_time=T_END,
        cfl=CFL,
        current_density=custom_current,
        frame_every=FRAME_EVERY,
        epsilon=smoothed_epsilon if EPSILON_SMOOTHING_SIGMA else epsilon,
        mu=mu,
        pml_cells=PML_CELLS if USE_PML else 0,
        pml_order=PML_ORDER,
        pml_reflection=PML_TARGET_REFLECTION,
        pml_sigma_max=PML_SIGMA_MAX,
        pml_type=PML_TYPE,
        cpml_kappa_max=CPML_KAPPA_MAX,
        cpml_alpha_max=CPML_ALPHA_MAX,
    )


def get_source_bounds():
    """Return the custom source's enclosing (3,2) box.

    Keep CUSTOM_CENTER/RADIUS consistent with custom_current's support.
    """
    center = CUSTOM_CENTER
    radius = CUSTOM_RADIUS
    if np.ndim(radius) != 0 or not np.isfinite(radius) or radius <= 0:
        raise ValueError("The active source radius in fdtd_3d.py must be positive and finite.")
    center = np.asarray(center, dtype=float)
    if center.shape != (3,) or not np.isfinite(center).all():
        raise ValueError("The active source center in fdtd_3d.py must contain three finite coordinates.")
    return np.column_stack((center - radius, center + radius))


def main(output_dir=None):
    """Solve once and save separate E/H PNGs and GIFs.

    output_dir defaults to src/outputs. Returns (result, paths), where
    paths["E"] and paths["H"] each contain "png" and "gif" paths.
    Both fields use the same sampled times, already aligned by the solver.
    """
    if AUTO_GRID:
        configure_grid()
    frames = {"E": [], "H": []}

    def record_frame(time, electric, centers, magnetic):
        """Sample both fields from this timestep; no second simulation."""
        frames["E"].append(sample_fields(time, electric, centers, "E", quantity=ELECTRIC_SLICE))
        frames["H"].append(sample_fields(time, magnetic, centers, "H", quantity=MAGNETIC_SLICE))

    result = timed_solve("FDTD", **get_simulation_settings(), on_frame=record_frame)
    if output_dir is None:
        output_dir = Path(__file__).resolve().parents[1] / "outputs"
    paths = {}
    plot_result = dict(result, raw_permittivity=epsilon, background_permittivity=DEFAULT_EPSILON)
    plot_seconds = 0.0
    for kind in ("E", "H"):
        paths[kind], seconds = timed_call(
            f"{kind} PNG/GIF export", save_results, plot_result, frames[kind], output_dir,
            fps=GIF_FPS, kind=kind,
            on_progress=lambda done, total: print_progress(done, total, f"{kind} GIF frames"),
        )
        plot_seconds += seconds
        frames[kind].clear()  # Release sampled frames after this field is exported.
    result["performance"]["plot_seconds"] = plot_seconds
    print(f"Solve + export total: {result['performance']['wall_seconds'] + plot_seconds:.3f} s")
    print(f"Grid: {NX} x {NY} x {NZ}; steps: {result['steps']}")
    print(f"Normalized dx,dy,dz: {result['spacing']}; dt: {result['dt']:.6g}")
    if USE_PML:
        absorber = result['pml']['type'].upper()
        print(f"{absorber} + PEC outer wall; physical bounds: {result['physical_bounds'].tolist()}")
        print(f"Normalized {absorber} sigma_max (x,y,z): {result['pml']['sigma_max']}")
    else:
        print("PEC-only reflecting walls")
    for kind in ("E", "H"):
        print(f"Saved {kind}: {paths[kind]['png']} and {paths[kind]['gif']}")
    return result, paths


if __name__ == "__main__":
    main()
