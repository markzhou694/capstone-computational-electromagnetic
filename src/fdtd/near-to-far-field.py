"""Direct time-domain Maxwell surface integration on latitude/longitude points.

1. Run fdtd_3d.custom_current and record E,H on a source-centered sphere.
2. Form Js = n x H, Ms = -n x E, rho = epsilon*n.E, rho_m = mu*n.H.
3. Evaluate the retarded data at t_r = t - |x-y|/c and sum area-weighted terms.

Green function: G(R,t-t') = delta(t-t'-R/c)/(4*pi*R).
The delta function performs the time integral: there is NO extra dt factor.
This evaluates known surface data, not an equation for unknown currents.
The full kernels retain 1/R and 1/R**2 terms; no far-field approximation.

Assumptions: zero initial fields, no incoming waves, all sources/material
contrasts enclosed, and a homogeneous lossless exterior continued to infinity.
PML errors in the recorded fields also affect the reconstructed fields.
Coordinates, fields and time use the same units as fdtd_3d, not ns.
"""

from pathlib import Path
import numpy as np
import fdtd_3d
import yee_solver
from figure_style import COLORS, material_label, save_figure, scientific_plot, boundary_label
from field_extraction import sphere_points, trilinear
from plot_fields import save_exterior_fields, save_reconstruction_error
from run_metrics import timed_solve, timed_call

# Editable settings. Bounds, source, materials, PML length and T_END come from fdtd_3d.py.
# FDTD cells use fdtd_3d.AUTO_GRID and its shared spectral/phase grid selection.
# With AUTO_GRID=False, use fdtd_3d.NX, NY, NZ directly.
RADIUS = None                    # None: enclose sampled material contrasts and source, with a stencil collar.
N_THETA = 256                     # Latitude rings; refine to check surface integration.
N_PHI = 256                      # Longitudes per ring.
OBSERVATION_POINT = (2.0, 5.0, 10.0)  # Must be strictly outside the integration sphere.
VALIDATION_POINT = (0.45, 0.10, 0.05)  # Outside the sphere, inside the physical box.
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs" / "near_to_far_field"


def sphere_quadrature(physical_bounds, radius=None, n_theta=16, n_phi=32):
    """Return existing sphere geometry plus area weights (Ns,).

    theta_i=(i+1/2)*pi/n_theta, phi_j=j*2*pi/n_phi.
    dS=(radius*dtheta)*(radius*sin(theta)*dphi). Integrating each patch gives
    w_ij=radius**2*dphi*[cos(i*dtheta)-cos((i+1)*dtheta)].
    These are patch areas, not equal weights; sum(w)=4*pi*radius**2.
    The latitude patches cover the entire sphere, including both polar caps.
    """
    sphere = sphere_points(physical_bounds, radius, n_theta, n_phi)
    edges = np.linspace(0, np.pi, n_theta + 1)
    ring_weight = sphere["radius"]**2 * (2*np.pi/n_phi) * (
        np.cos(edges[:-1]) - np.cos(edges[1:]))
    sphere["weights"] = np.repeat(ring_weight, n_phi)
    return sphere


def automatic_radius(settings, nodes, centers, physical_bounds, validation_point=None):
    """Choose a source-centered sphere enclosing resolved epsilon/mu contrasts.

    A cell diagonal pads the sampled material extent; another separates the
    sphere's interpolation stencil from it. Keep a diagonal before the PML.
    If supplied, the validation probe must remain outside the sphere.
    Subgrid/unsampled objects still require an explicit geometry check.
    """
    center = np.asarray(fdtd_3d.CUSTOM_CENTER, dtype=float)
    collar = np.linalg.norm([axis[1]-axis[0] for axis in nodes])
    enclosed = float(fdtd_3d.CUSTOM_RADIUS)
    for name, kind in (("epsilon", "E"), ("mu", "H")):
        background = None
        for component in range(3):
            axes = [centers[d] if ((d == component) == (kind == "E")) else nodes[d]
                    for d in range(3)]
            xyz = np.meshgrid(*axes, indexing="ij", sparse=True)
            values = yee_solver.sample_material(settings[name], [xyz], name)[0]
            if background is None:
                background = float(values.flat[0])
            contrast = ~np.isclose(values, background, rtol=1e-12, atol=0)
            if np.any(contrast):
                radius_squared = sum((q-center[d])**2 for d, q in enumerate(xyz))
                enclosed = max(enclosed, np.sqrt(radius_squared[contrast].max()) + collar)
    wall = min(np.min(center-physical_bounds[:, 0]), np.min(physical_bounds[:, 1]-center))
    lower, upper = enclosed + collar, wall - collar
    if validation_point is not None:
        probe = np.asarray(validation_point, dtype=float)
        if probe.shape != (3,) or not np.isfinite(probe).all():
            raise ValueError("validation_point must contain three finite coordinates.")
        upper = min(upper, np.linalg.norm(probe-center))
    if lower >= upper:
        raise ValueError(f"No safe sphere: need {lower:.8g} < R < {upper:.8g}. "
                         "Enlarge the physical box, move the validation probe outward, or refine the grid.")
    radius = (lower + upper)/2
    print(f"Auto sphere: allowed R=({lower:.8g}, {upper:.8g}); R={radius:.8g}; "
          f"stencil collar={collar:.8g}", flush=True)
    return radius


def exterior_materials(settings, nodes, centers, sphere):
    """Read epsilon_b, mu_b; check a homogeneous collar and grid exterior.

    Check native Yee material samples from radius-one_cell_diagonal outward.
    The collar keeps interpolation stencils away from material interfaces.
    This sampled check cannot detect unresolved objects or anything outside
    the FDTD box; the user must continue this same background to infinity.
    """
    spacing = np.array([q[1] - q[0] for q in nodes])
    collar = np.linalg.norm(spacing)
    center, radius = sphere["center"], sphere["radius"]
    bounds = sphere["physical_bounds"]
    clearance = min(np.min(center-bounds[:, 0]), np.min(bounds[:, 1]-center))
    if radius <= sphere["source_radius"] + collar or radius + collar >= clearance:
        raise ValueError("Leave one cell diagonal between sphere, source and PML; refine or change RADIUS.")
    background = []
    for name, kind in (("epsilon", "E"), ("mu", "H")):
        constant = None
        for component in range(3):
            axes = [centers[d] if ((d == component) == (kind == "E")) else nodes[d]
                    for d in range(3)]
            xyz = np.meshgrid(*axes, indexing="ij", sparse=True)
            values = yee_solver.sample_material(settings[name], [xyz], name)[0]
            if constant is None:
                constant = float(values.flat[0])
            r_squared = sum((q-center[d])**2 for d, q in enumerate(xyz))
            outside = r_squared >= (radius-collar)**2
            if not np.allclose(values[outside], constant, rtol=1e-12, atol=0):
                raise ValueError(f"{name} varies in the sphere collar/exterior; enlarge RADIUS or move the object.")
        background.append(constant)
    return tuple(background)


def record_surface(settings=None, radius=None, n_theta=16, n_phi=32, validation_point=None):
    """Run one PML simulation; return sphere histories and an optional probe.

    Default settings are read from fdtd_3d. E,H have shape (Nt,Ns,3), with
    Cartesian x,y,z columns, at times (Nt,). Record EVERY solver step,
    independent of the visualization FRAME_EVERY. H is already time-aligned.
    Full-grid snapshots are not retained. Memory scales as Nt*Ns, not Nt*Nx*Ny*Nz.
    If validation_point is given, also return probe_electric/probe_magnetic
    (Nt,3) at the SAME times. The probe stencil must stay before the PML.
    """
    settings = dict(fdtd_3d.get_simulation_settings() if settings is None else settings)
    pml_cells = settings.get("pml_cells", 0)
    if pml_cells <= 0:
        raise ValueError("Enable PML for this outgoing-field experiment.")
    if 2*pml_cells >= min(settings["cells"]):
        raise ValueError("PML must leave a physical interior.")
    nodes = [np.linspace(low, high, n+1)
             for (low, high), n in zip(settings["bounds"], settings["cells"])]
    centers = [(q[:-1] + q[1:])/2 for q in nodes]
    physical_bounds = np.array([(q[pml_cells], q[-pml_cells-1]) for q in nodes])
    if radius is None:
        radius = automatic_radius(settings, nodes, centers, physical_bounds, validation_point)
    sphere = sphere_quadrature(physical_bounds, radius, n_theta, n_phi)
    epsilon, mu = exterior_materials(settings, nodes, centers, sphere)
    sample_points = sphere["points"]
    if validation_point is not None:
        validation_point = np.asarray(validation_point, dtype=float)
        if validation_point.shape != (3,) or not np.isfinite(validation_point).all():
            raise ValueError("validation_point must contain three finite coordinates.")
        if np.linalg.norm(validation_point-sphere["center"]) <= sphere["radius"]:
            raise ValueError("Validation point must be outside the sphere.")
        spacing = np.array([q[1]-q[0] for q in nodes])
        if (np.any(validation_point <= physical_bounds[:, 0] + spacing)
                or np.any(validation_point >= physical_bounds[:, 1] - spacing)):
            raise ValueError("Keep the validation point more than one cell inside the physical box.")
        sample_points = np.vstack((sample_points, validation_point))

    x, y, z = nodes
    xc, yc, zc = centers
    e_axes = ((xc, y, z), (x, yc, z), (x, y, zc))
    h_axes = ((x, yc, zc), (xc, y, zc), (xc, yc, z))
    times, electric_history, magnetic_history = [], [], []
    probe_electric, probe_magnetic = [], []

    def record(time, electric, unused_centers, magnetic):
        times.append(time)
        for fields, axes, history, probe in (
                (electric, e_axes, electric_history, probe_electric),
                (magnetic, h_axes, magnetic_history, probe_magnetic)):
            samples = np.empty((len(sample_points), 3))
            for component in range(3):
                # Interpolate from each component's own edges/faces, not cell centers.
                samples[:, component] = trilinear(fields[component], axes[component], sample_points)
            history.append(samples[:len(sphere["points"])])
            if validation_point is not None:
                probe.append(samples[-1])

    print(f"Grid: {settings['cells']}; recording to t={settings['end_time']:g}", flush=True)
    print(f"Sphere: R={sphere['radius']:g}, {len(sphere['points'])} points;interior epsilon={fdtd_3d.SPHERE_EPSILON}, mu={1}; exterior epsilon={epsilon:g}, mu={mu:g}")
    settings.update(frame_every=1, on_frame=record)
    result = timed_solve("Surface FDTD", **settings)
    sphere.update(times=np.array(times), electric=np.array(electric_history),
                  magnetic=np.array(magnetic_history), epsilon=epsilon, mu=mu,
                  material_note=material_label(result) + rf"; exterior $\varepsilon_b={epsilon:g}$",
                  dt=result["dt"], cells=np.array(result["cells"]), spacing=result["spacing"])
    sphere.update(pml_type=result["pml"]["type"],
                  cpml_kappa_max=result["pml"].get("kappa_max", 1.),
                  cpml_alpha_max=result["pml"].get("alpha_max", 0.))
    if validation_point is not None:
        sphere.update(validation_point=validation_point,
                      probe_electric=np.array(probe_electric), probe_magnetic=np.array(probe_magnetic))
    return sphere  # The full-grid solver result can now be released.


def delayed_values(times, values, retarded_times):
    """Linear interpolation of (Nt,3) data; zero before t=0, never pad the future."""
    if np.any(retarded_times > times[-1] + 1e-12*max(1, abs(times[-1]))):
        raise ValueError("Missing future surface data; increase fdtd_3d.T_END.")
    query = np.minimum(retarded_times, times[-1])  # Only absorb endpoint roundoff.
    result = np.empty((len(query), 3))
    for component in range(3):
        result[:, component] = np.interp(query, times, values[:, component], left=0.0)
    return result


def reconstruct_fields(surface, point, times=None):
    """Return E,H (No,3) and observation times (No,) at one exterior point.

    surface comes from record_surface or np.load('surface_history.npz').
    With r=|point-y| and u=(point-y)/r, evaluate ALL source terms at t-r/c:

      Js=n x H, Ms=-n x E, rho=epsilon*n.E, rho_m=mu*n.H
      E = sum w/(4*pi) * [-mu*Js_dot/r
            + u/epsilon*(rho/r**2 + rho_dot/(c*r))
            + u x (Ms/r**2 + Ms_dot/(c*r))]
      H = sum w/(4*pi) * [-u x (Js/r**2 + Js_dot/(c*r))
            - epsilon*Ms_dot/r + u/mu*(rho_m/r**2 + rho_m_dot/(c*r))]

    Dots: second-order finite differences in time, then linear interpolation.
    Normal traces supply the equivalent charges; tangential-current terms
    alone would omit part of the exact finite-distance field.

    Default output times: surface times + minimum sphere-to-point travel time.
    No output uses unrecorded future data. A short record may not contain the
    entire pulse; increase T_END for a longer waveform. Points on/inside the
    sphere are rejected; points very close to it need finer angular sampling.
    """
    source_times = np.asarray(surface["times"], dtype=float)
    electric = np.asarray(surface["electric"], dtype=float)
    magnetic = np.asarray(surface["magnetic"], dtype=float)
    points, normals = np.asarray(surface["points"]), np.asarray(surface["normals"])
    weights = np.asarray(surface["weights"])
    epsilon, mu = float(surface["epsilon"]), float(surface["mu"])
    if not np.isfinite([epsilon, mu]).all() or min(epsilon, mu) <= 0:
        raise ValueError("Exterior epsilon and mu must be positive finite constants.")
    if (source_times.ndim != 1 or len(source_times) < 3 or source_times[0] != 0
            or not np.isfinite(source_times).all() or np.any(np.diff(source_times) <= 0)):
        raise ValueError("Need at least three increasing surface times, starting at zero.")
    shape = (len(source_times), len(points), 3)
    for field in (electric, magnetic):
        if field.shape != shape or not np.isfinite(field).all() or np.any(field[0] != 0):
            raise ValueError("E,H must be finite (Nt,Ns,3) arrays with zero initial fields.")
    point = np.asarray(point, dtype=float)
    if point.shape != (3,) or not np.isfinite(point).all():
        raise ValueError("point must contain three finite coordinates.")
    gap = np.linalg.norm(point-surface["center"]) - float(surface["radius"])
    if gap <= 0:
        raise ValueError("Observation point must be strictly outside the sphere.")
    c = 1 / np.sqrt(epsilon*mu)
    if times is None:
        times = source_times + gap/c
    times = np.asarray(times, dtype=float)
    if times.ndim != 1 or len(times) == 0 or not np.isfinite(times).all():
        raise ValueError("Observation times must be a finite nonempty one-dimensional array.")
    if np.max(times) > source_times[-1] + gap/c + 1e-12*max(1, source_times[-1]):
        raise ValueError("Observation time needs future surface data; increase fdtd_3d.T_END.")

    # Uniform-grid interior: F_dot[n] = (F[n+1]-F[n-1])/(2*dt).
    # At both record endpoints, use second-order one-sided differences.
    dE = np.gradient(electric, source_times, axis=0, edge_order=2)
    dH = np.gradient(magnetic, source_times, axis=0, edge_order=2)
    E_out, H_out = np.zeros((len(times), 3)), np.zeros((len(times), 3))
    for q in range(len(points)):
        if weights[q] == 0:  # Older saved histories may contain zero-weight poles.
            continue
        displacement = point - points[q]
        r = np.linalg.norm(displacement)
        u, n = displacement/r, normals[q]
        t_retarded = times - r/c
        E = delayed_values(source_times, electric[:, q], t_retarded)
        H = delayed_values(source_times, magnetic[:, q], t_retarded)
        E_dot = delayed_values(source_times, dE[:, q], t_retarded)
        H_dot = delayed_values(source_times, dH[:, q], t_retarded)

        Js, Js_dot = np.cross(n, H), np.cross(n, H_dot)
        Ms, Ms_dot = -np.cross(n, E), -np.cross(n, E_dot)
        rho, rho_dot = epsilon*(E @ n), epsilon*(E_dot @ n)
        rho_m, rho_m_dot = mu*(H @ n), mu*(H_dot @ n)

        E_term = (-mu*Js_dot/r
                  + (rho/r**2 + rho_dot/(c*r))[:, None]*u/epsilon
                  + np.cross(u, Ms/r**2 + Ms_dot/(c*r)))
        H_term = (-np.cross(u, Js/r**2 + Js_dot/(c*r))
                  - epsilon*Ms_dot/r
                  + (rho_m/r**2 + rho_m_dot/(c*r))[:, None]*u/mu)
        E_out += weights[q]/(4*np.pi) * E_term
        H_out += weights[q]/(4*np.pi) * H_term
    exterior = dict(times=times, electric=E_out, magnetic=H_out, point=point,
                    epsilon=epsilon, mu=mu, material_note=material_label(surface))
    for key in ('pml_type', 'cpml_kappa_max', 'cpml_alpha_max'):
        if key in surface:
            exterior[key] = surface[key]
    return exterior


def validate_reconstruction(surface):
    """Compare reconstructed E/H with the direct probe from the SAME FDTD run.

    Return times (Nt,), point (3,), reconstructed/reference fields (Nt,3),
    error/norm curves (Nt,) and relative_time_l2_E/H (scalars).
    For F=E,H, use the Cartesian vector norm at this one point:
        D_F[n] = sqrt(sum_k (F_rec[n,k] - F_probe[n,k])**2)
        A_F[n] = sqrt(sum_k F_probe[n,k]**2), k=x,y,z
        peak_normalized_F[n] = D_F[n] / max_m A_F[m]
        relative_time_l2_F = sqrt(sum_n D_F[n]**2 / sum_n A_F[n]**2)
    The common dt cancels in the last ratio (uniform solver times).
    A zero reference gives NaN for relative errors; absolute errors remain.
    This tests reconstruction consistency with FDTD, not exact-field accuracy.
    """
    # Explicit times: compare the same physical t, with no waveform shifting.
    comparison = reconstruct_fields(surface, surface["validation_point"], times=surface["times"])
    for key, label in (("electric", "E"), ("magnetic", "H")):
        reference = np.asarray(surface["probe_" + key])
        if reference.shape != comparison[key].shape or not np.isfinite(reference).all():
            raise ValueError("Probe E/H must be finite arrays of shape (Nt,3).")
        difference = np.linalg.norm(comparison[key] - reference, axis=1)
        reference_norm = np.linalg.norm(reference, axis=1)
        peak = reference_norm.max()
        time_norm = np.linalg.norm(reference_norm)
        comparison["reference_" + key] = reference
        comparison["absolute_" + label] = difference
        comparison["reference_norm_" + label] = reference_norm
        comparison["peak_normalized_" + label] = (
            difference / peak if peak > 0 else np.full_like(difference, np.nan))
        comparison["relative_time_l2_" + label] = (
            np.linalg.norm(difference) / time_norm if time_norm > 0 else np.nan)
    return comparison


@scientific_plot
def show_the_sphere(output_dir=None, *, pml_type=None):
    """Draw the radius-selection rule in 3D with illustrative lengths."""
    from itertools import product, combinations
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    absorber = boundary_label(fdtd_3d.PML_TYPE if pml_type is None else pml_type)
    # The material ellipsoid's farthest point is its positive x tip.
    r_src, r_mat, d_pml = 0.12, 0.43, 1.28
    h = 0.11 / np.sqrt(3)
    diagonal = np.sqrt(3)*h
    r_enc = max(r_src, r_mat + diagonal)
    r_min = r_enc + diagonal
    pml_limit = d_pml - diagonal
    probe_distance = 1.07  # Illustrate the case where the optional probe caps R.
    r_max = min(pml_limit, probe_distance)
    radius = (r_min + r_max)/2

    blue, orange = COLORS[:2]
    ink = "#404040"
    wall = 1.50  # Half-width including the PML in this drawing.
    fig = plt.figure(figsize=(11, 5.7), layout="constrained")
    panels = fig.add_gridspec(1, 2, width_ratios=(1.12, 1))
    geometry = fig.add_subplot(panels[0], projection="3d", proj_type="ortho",
                               computed_zorder=False)
    ruler = fig.add_subplot(panels[1])
    try:
        # Shaded rear slabs show the PML; the near slabs are open in this view.
        pml_color = "#DCE3EB"
        square = np.array([[-wall, -wall], [wall, -wall], [wall, wall], [-wall, wall]])
        pml_faces = []
        for axis in range(3):
            rear = np.insert(square, axis, -wall, axis=1)
            inner = rear.copy()
            inner[:, axis] = -d_pml
            pml_faces.append(inner)
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
                pml_faces.append([rear[a], rear[b], inner[b], inner[a]])
        geometry.add_collection3d(Poly3DCollection(pml_faces, facecolor=pml_color,
                                                     edgecolor="none", alpha=.48, zorder=0))
        for half_width, color in ((wall, "#A3ACB8"), (d_pml, ink)):
            corners = np.array(list(product((-half_width, half_width), repeat=3)))
            for a, b in combinations(corners, 2):
                if np.count_nonzero(a != b) == 1:
                    geometry.plot(*np.stack((a, b)).T, color=color, lw=.75, zorder=1)

        theta, phi = np.meshgrid(np.linspace(0, np.pi, 49), np.linspace(0, 2*np.pi, 73))
        unit_x, unit_y, unit_z = np.sin(theta)*np.cos(phi), np.sin(theta)*np.sin(phi), np.cos(theta)
        material_color = "#EDB120"
        material_center = .29
        geometry.plot_surface(material_center+(r_mat-material_center)*unit_x,
                              .16*unit_y, .16*unit_z, color=material_color,
                              linewidth=0, alpha=.95, zorder=2)
        geometry.plot_surface(r_src*unit_x, r_src*unit_y, r_src*unit_z,
                              color=orange, linewidth=0, zorder=2)
        for size, color, style, stride, width, opacity in (
                (r_enc, ink, "--", 12, .65, .58), (radius, blue, "-", 6, .85, .82)):
            geometry.plot_wireframe(size*unit_x, size*unit_y, size*unit_z,
                                    rstride=stride, cstride=stride, color=color,
                                    ls=style, linewidth=width, alpha=opacity, zorder=3)
        geometry.text(0, 0, 0, r"$\mathbf{c}$", color="white", fontsize=9,
                      ha="center", va="center", zorder=4)
        geometry.set(xlim=(-wall, wall), ylim=(-wall, wall), zlim=(-wall, wall),
                     title=f"Source, sampling sphere, and {absorber}")
        geometry.set_box_aspect((1, 1, 1), zoom=1.04)
        geometry.view_init(elev=22, azim=67)
        geometry.set_axis_off()
        frame = Rectangle((0, 0), 1, 1, transform=geometry.transAxes, fill=False,
                          edgecolor="#262626", lw=.8)
        frame.set_in_layout(False)
        fig.add_artist(frame)
        geometry.legend(handles=[
            Patch(facecolor=orange, label="Source support"),
            Patch(facecolor=material_color, label="Material contrast"),
            Patch(facecolor=pml_color, label=f"{absorber} (cutaway)"),
            Line2D([], [], color=ink, ls="--", label=r"Enclosure $r_{\rm enc}$"),
            Line2D([], [], color=blue, label=r"Sampling sphere $R$"),
        ], loc="upper center", bbox_to_anchor=(.5, 0), ncols=2)

        ruler.set(xlim=(.34, 1.39), ylim=(0, 3.85), xticks=[], yticks=[],
                  title="Distances from the source center")
        ruler.text(.5, .93, r"$r_{\rm enc}=\max\{r_{\rm src},\,r_{\rm mat}+\delta\}$",
                   transform=ruler.transAxes, ha="center")

        # All bars use the same radial scale. End ticks mark the named radii.
        def distance_bar(left, right, level, left_label, right_label):
            ruler.hlines(level, left, right, color=ink, lw=1.15)
            ruler.vlines([left, right], level-.06, level+.06, color=ink, lw=1.15)
            ruler.text((left+right)/2, level+.12, r"$\delta$", ha="center")
            ruler.text(left, level-.16, left_label, ha="center", va="top")
            ruler.text(right, level-.16, right_label, ha="center", va="top")

        ruler.text(.485, 3.10, "Material padding", ha="center", fontsize=10)
        ruler.text(1.22, 3.10, f"{absorber} clearance", ha="center", fontsize=10)
        distance_bar(r_mat, r_enc, 2.67, r"$r_{\rm mat}$", r"$r_{\rm enc}$")
        distance_bar(pml_limit, d_pml, 2.67, r"$d_{\rm PML}-\delta$", r"$d_{\rm PML}$")
        ruler.text(.60, 2.00, "Stencil clearance", ha="center", fontsize=10)
        distance_bar(r_enc, r_min, 1.57, r"$r_{\rm enc}$", r"$R_{\min}$")

        level = .78
        ruler.hlines(level, r_min, r_max, color=blue, lw=2.1)
        ruler.vlines([r_min, radius, r_max], level-.09, level+.09, color=blue, lw=1.65)
        ruler.text(r_min, level-.16, r"$R_{\min}$", ha="center", va="top")
        ruler.text(r_max, level-.16, r"$R_{\max}=d_{\rm probe}$", ha="center", va="top")
        ruler.text(radius, level+.16, r"$R=(R_{\min}+R_{\max})/2$",
                   ha="center", color=blue)
        ruler.text(.5, -.08, r"$R_{\max}=\min\{d_{\rm PML}-\delta,\,d_{\rm probe}\}$"
                   "  (when a probe is used)", transform=ruler.transAxes, ha="center", fontsize=10)
        fig.suptitle(r"Choosing the sampling sphere radius  |  $\delta=\sqrt{3}\,h$")
        directory = OUTPUT_DIR if output_dir is None else Path(output_dir)
        path, _ = save_figure(fig, directory / "sphere_placement.png", show_material=False)
    finally:
        plt.close(fig)
    return path


def main(output_dir=None):
    """Run FDTD once; save exterior fields and a same-time probe validation."""
    if fdtd_3d.AUTO_GRID:
        # Select h and cell counts, update PML thickness, and print diagnostics.
        fdtd_3d.configure_grid()
    settings = fdtd_3d.get_simulation_settings()
    output_dir = OUTPUT_DIR if output_dir is None else Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    surface = record_surface(settings, radius=RADIUS, n_theta=N_THETA, n_phi=N_PHI,
                             validation_point=VALIDATION_POINT)
    np.savez(output_dir / "surface_history.npz", **surface)
    sphere_figure = show_the_sphere(output_dir)
    exterior, seconds = timed_call("Retarded surface integral", reconstruct_fields,
                                   surface, OBSERVATION_POINT)
    np.savez(output_dir / "exterior_fields.npz", **exterior)
    figure = save_exterior_fields(exterior, output_dir)
    validation, seconds = timed_call("Probe reconstruction", validate_reconstruction, surface)
    np.savez(output_dir / "reconstruction_validation.npz", **validation)
    error_figure = save_reconstruction_error(validation, output_dir)
    print(f"Validation point: {validation['point']}; compared at the original solver times")
    for label in ("E", "H"):
        print(f"{label}: relative time-L2 error = {validation['relative_time_l2_' + label]:.3%}; "
              f"maximum peak-normalized error = {validation['peak_normalized_' + label].max():.3%}")
    print(f"Observation point: {exterior['point']}; t=[{exterior['times'][0]:.6g}, {exterior['times'][-1]:.6g}]")
    print(f"Saved surface_history.npz and exterior_fields.npz in {output_dir}")
    print(f"Saved sphere placement: {sphere_figure} and {sphere_figure.with_suffix('.pdf')}")
    print(f"Saved field plot: {figure}")
    print(f"Saved validation: {error_figure} and reconstruction_validation.npz")
    return surface, exterior


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--show-sphere", action="store_true",
                        help="Draw the sphere radius-selection schematic.")
    args = parser.parse_args()
    if args.show_sphere:
        path = show_the_sphere()
        print(path)
        print(path.with_suffix(".pdf"))
    else:
        main()
