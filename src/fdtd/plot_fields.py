"""Plot E or H from a normalized-unit Yee solver result.

Workflow: sample_fields(...) -> frames -> save_results(...).
Only drawing/export needs Matplotlib and Pillow. Sampling needs only NumPy.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from figure_style import (
    scientific_plot, save_figure, SCIENTIFIC_STYLE, material_label, sphere_sampling_label, COLORS,
    boundary_label,
)


SLICE_COMPONENT = "z"       # Show signed "x", "y", or "z" on all three slices.
ARROW_LENGTH = 0.12          # Longest arrow / shortest box side, per frame.


def cell_center_fields(field, kind="E"):
    """Average a staggered field to cell centers, without changing inputs.

    Inputs: field=(Fx,Fy,Fz), three Yee arrays; kind is "E" or "H".
        E shapes: (Nx,Ny+1,Nz+1), (Nx+1,Ny,Nz+1), (Nx+1,Ny+1,Nz).
        H shapes: (Nx+1,Ny,Nz), (Nx,Ny+1,Nz), (Nx,Ny,Nz+1).
    Returns: (Fx_center,Fy_center,Fz_center), each shape (Nx,Ny,Nz).
    Normalized field units are unchanged. This is for display only.
    """
    fx, fy, fz = field
    if kind == "E":
        # Each cell has four parallel E edges for each component.
        fx = (fx[:, :-1, :-1] + fx[:, 1:, :-1] + fx[:, :-1, 1:] + fx[:, 1:, 1:]) / 4
        fy = (fy[:-1, :, :-1] + fy[1:, :, :-1] + fy[:-1, :, 1:] + fy[1:, :, 1:]) / 4
        fz = (fz[:-1, :-1, :] + fz[1:, :-1, :] + fz[:-1, 1:, :] + fz[1:, 1:, :]) / 4
    elif kind == "H":
        # Each cell has two opposite H faces for each component.
        fx = (fx[:-1, :, :] + fx[1:, :, :]) / 2
        fy = (fy[:, :-1, :] + fy[:, 1:, :]) / 2
        fz = (fz[:, :, :-1] + fz[:, :, 1:]) / 2
    else:
        raise ValueError('kind must be "E" or "H".')
    return fx, fy, fz


def sample_fields(time, field, centers, kind="E", slice_center=None, *, quantity=None):
    """Copy three field slices and sparse vectors into one frame.

    Inputs: time; field=(Fx,Fy,Fz) with Yee shapes for kind="E" or "H";
            centers=(xc,yc,zc), 1D arrays of lengths Nx,Ny,Nz.
    Returns: dict with time, kind, component, maximum=max|F|, vectors (3 arrays),
        planes=(xy,xz,yz) of shapes (Nx,Ny), (Nx,Nz), (Ny,Nz).
        vectors use strides max(1,Nx//10), max(1,Ny//10), max(1,Nz//10).
        quantity selects x, y, z, or magnitude. The default is SLICE_COMPONENT.
    Optional slice_center=(x,y,z) selects the nearest cell-center slices;
    otherwise use indices Nx//2, Ny//2, Nz//2. Returned arrays own
    their data and may be kept after the solver advances.
    """
    fx, fy, fz = cell_center_fields(field, kind)
    if quantity is None:
        quantity = SLICE_COMPONENT
    if quantity not in ("x", "y", "z", "magnitude"):
        raise ValueError("Choose x, y, z or magnitude for the slice quantity.")
    magnitude = np.sqrt(fx**2 + fy**2 + fz**2)
    component = magnitude if quantity == "magnitude" else (fx, fy, fz)["xyz".index(quantity)]
    nx, ny, nz = magnitude.shape
    ix, iy, iz = nx // 2, ny // 2, nz // 2
    if tuple(len(q) for q in centers) != (nx, ny, nz):
        raise ValueError("centers must match the cell-centered field shape.")
    if slice_center is not None:
        ix, iy, iz = [int(np.argmin(abs(q - value)))
                      for q, value in zip(centers, slice_center)]
    samples = (
        slice(None, None, max(1, nx // 10)),
        slice(None, None, max(1, ny // 10)),
        slice(None, None, max(1, nz // 10)),
    )
    return {
        "time": float(time),
        "kind": kind,
        "component": quantity,
        "slice_positions": tuple(centers[d][i] for d, i in enumerate((ix, iy, iz))),
        "maximum": float(magnitude.max()),
        "vectors": (fx[samples].copy(), fy[samples].copy(), fz[samples].copy()),
        "planes": (
            component[:, :, iz].copy(),
            component[:, iy, :].copy(),
            component[ix, :, :].copy(),
        ),
    }


@scientific_plot
def field_view(result, maximum, kind="E", component=SLICE_COMPONENT):
    """Create a 3D-vector panel and three field slice panels.

    Inputs: result dict from solve (uses bounds and centers); maximum is a
        nonnegative common field scale; kind is "E" or "H"; component is x/y/z or magnitude.
    Returns: a view dict for draw_frame, containing figure, vector_ax,
        positions=(x,y,z) sampled grids, arrow_length, maximum, arrows,
        images (three slice artists), title, kind and component.
    Colors use one fixed symmetric-log scale: linear below 1% of maximum,
    logarithmic above it. Arrow lengths are rescaled in draw_frame.
    Uses a noninteractive Matplotlib backend. Caller must close view['figure'].
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import SymLogNorm, LinearSegmentedColormap

    if kind not in ("E", "H"):
        raise ValueError('kind must be "E" or "H".')
    if component not in ("x", "y", "z", "magnitude"):
        raise ValueError('component must be "x", "y", "z", or "magnitude".')
    if not np.isfinite(maximum) or maximum < 0:
        raise ValueError("maximum must be nonnegative and finite.")
    bounds, centers = result["bounds"], result["centers"]
    maximum = max(maximum, 1e-30)
    if component == "magnitude":
        minimum = 0
        colors = "viridis"
        label = rf"$|\mathbf{{{kind}}}|$"
        ticks = [0, 0.01*maximum, 0.1*maximum, maximum]
    else:
        minimum = -maximum
        colors = LinearSegmentedColormap.from_list(
            "signed_field", ["#2166AC", "#F7F7F7", "#B2182B"], N=257)
        label = rf"${kind}_{{{component}}}$"
        ticks = [-maximum, -0.01*maximum, 0, 0.01*maximum, maximum]
    color_scale = SymLogNorm(linthresh=0.01*maximum, vmin=minimum, vmax=maximum)
    fig = plt.figure(figsize=(10, 8), layout="constrained")
    vector_ax = fig.add_subplot(2, 2, 1, projection="3d")
    sampled_centers = []
    for q in centers:
        sampled_centers.append(q[::max(1, len(q) // 10)])
    positions = np.meshgrid(*sampled_centers, indexing="ij")
    vector_ax.set(
        xlim=bounds[0], ylim=bounds[1], zlim=bounds[2],
        xlabel="$x$", ylabel="$y$", zlabel="$z$",
        title=f"{kind} vectors (scaled)",
    )
    lengths = bounds[:, 1] - bounds[:, 0]
    vector_ax.set_box_aspect(lengths)
    arrow_length = ARROW_LENGTH * min(lengths)

    mesh = result.get("geometry_mesh")
    if mesh is not None:
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        vector_ax.add_collection3d(Poly3DCollection(
            mesh.vertices[mesh.faces], facecolor="gold", edgecolor="none", alpha=0.25))
        interior = result["physical_bounds"]
        vector_ax.set(xlim=interior[0], ylim=interior[1], zlim=interior[2])
        vector_ax.set_title(f"{kind} vectors | bunny")

    images = []
    # Each tuple gives (horizontal axis, vertical axis, fixed axis): xy,xz,yz.
    for panel, (a, b, fixed) in enumerate(((0, 1, 2), (0, 2, 1), (1, 2, 0)), start=2):
        ax = fig.add_subplot(2, 2, panel)
        blank = np.zeros((len(centers[b]), len(centers[a])))
        image = ax.imshow(
            blank, origin="lower", extent=(*bounds[a], *bounds[b]),
            cmap=colors, norm=color_scale, aspect="equal",
        )
        position = centers[fixed][len(centers[fixed]) // 2]
        if "slice_positions" in result:
            position = result["slice_positions"][fixed]
        ax.set(
            xlabel=f"{'xyz'[a]}", ylabel=f"{'xyz'[b]}",
            title=f"{'xyz'[fixed]} = {position:.3g}",
        )
        fig.colorbar(
            image, ax=ax, label=f"{label} (symlog)",
            ticks=ticks, format="%.2g",
        )
        if "pml" in result:
            from matplotlib.patches import Rectangle
            interior = result["physical_bounds"]
            ax.add_patch(Rectangle(
                (interior[a, 0], interior[b, 0]),
                interior[a, 1] - interior[a, 0], interior[b, 1] - interior[b, 0],
                fill=False, edgecolor="#36434F", linestyle="--", linewidth=1,
            ))
        if "raw_permittivity" in result:
            coords = [None] * 3
            coords[a], coords[b] = np.meshgrid(centers[a], centers[b], indexing="xy", sparse=True)
            coords[fixed] = position
            raw = result["raw_permittivity"](*coords)
            inside = np.broadcast_to(raw, blank.shape) != result["background_permittivity"]
            if inside.any() and not inside.all():
                ax.contour(centers[a], centers[b], inside, levels=[0.5],
                           colors=["#222222"], linewidths=1.2)
                ax.set_title(f"{'xyz'[fixed]} = {position:.3g} | raw material outline")
        if mesh is not None:
            # Actual mesh/plane intersection, not a projected silhouette.
            import matplotlib.patheffects as effects
            origin = np.zeros(3)
            origin[fixed] = position
            normal = np.eye(3)[fixed]
            from trimesh.intersections import mesh_plane
            from matplotlib.collections import LineCollection
            segments = mesh_plane(mesh, plane_normal=normal, plane_origin=origin)
            outline = LineCollection(segments[:, :, [a, b]], colors="gold", linewidths=1.5)
            outline.set_path_effects([effects.Stroke(linewidth=3, foreground="black"),
                                      effects.Normal()])
            ax.add_collection(outline)
            interior = result["physical_bounds"]
            ax.set(xlim=interior[a], ylim=interior[b])
        images.append(image)
    return {
        "figure": fig,
        "vector_ax": vector_ax,
        "positions": positions,
        "arrow_length": arrow_length,
        "maximum": maximum,
        "arrows": None,
        "arrow_color": COLORS[0] if mesh is not None else "midnightblue",
        "images": images,
        "title": fig.suptitle(""),
        "quantity_label": label,
        "kind": kind,
        "component": component,
        "material_note": material_label(result),
        "boundary_label": boundary_label(result if "pml" in result or "pml_type" in result else "pec"),
    }


def draw_frame(frame, view):
    """Update an existing view with one sampled frame.

    Inputs: frame dict from sample_fields; view dict from field_view.
    Returns: None. Updates view's artists and arrows in place; does not
    change the frame. Frame and view must use the same grid, kind and component.
    Arrow length = longest_length * sqrt(|F| / largest_sampled_|F|).
    This makes weak vectors visible. Fixed colorbar values retain amplitudes.
    """
    if frame["kind"] != view["kind"] or frame["component"] != view["component"]:
        raise ValueError("Frame and view must use the same field kind and component.")
    if view["arrows"] is not None:
        view["arrows"].remove()
    x, y, z = view["positions"]
    fx, fy, fz = frame["vectors"]
    magnitude = np.sqrt(fx**2 + fy**2 + fz**2)
    # Square-root lengths reveal weaker vectors; directions are unchanged.
    vector_max = max(float(magnitude.max()), 1e-12*view["maximum"], 1e-30)
    keep = magnitude > 0.02 * vector_max
    length = view["arrow_length"] * np.sqrt(magnitude[keep] / vector_max)
    scale = length / magnitude[keep]
    view["arrows"] = view["vector_ax"].quiver(
        x[keep], y[keep], z[keep],
        scale * fx[keep], scale * fy[keep], scale * fz[keep],
        color=view["arrow_color"], linewidth=1.2, arrow_length_ratio=0.4, pivot="middle",
    )
    for image, plane in zip(view["images"], frame["planes"]):
        image.set_data(plane.T)
    view["title"].set_text(
        rf"{view['quantity_label']} | $t = {frame['time']:.3f}$ | "
        f"{view['boundary_label']}\n{view['material_note']}"
    )


@scientific_plot
def save_results(result, frames, output_dir, fps=12, kind="E", on_progress=None):
    """Save the last frame as PNG and the frame sequence as a looping GIF.

    Inputs: result dict from solve; nonempty chronological list of frames
        from sample_fields on that same grid and kind; output_dir (str/Path);
        positive fps (playback frames/s); kind="E" or "H".
        Optional on_progress(completed_frames, total_frames) reports rendering.
    Returns: {'png': Path, 'gif': Path, 'pdf': Path} for the requested field.
    Creates output_dir and replaces all three files on success. Signed colors
    have one fixed symmetric-log scale; arrows are rescaled in each frame.
    Rendering completes in a temporary folder
    before replacing outputs; rendering errors leave previous files intact.
    Closes the figure even when rendering fails. Inputs are not changed.
    """
    if not frames:
        raise ValueError("frames must contain at least one sampled frame.")
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be positive and finite.")
    if any(frame["kind"] != kind for frame in frames):
        raise ValueError("All frames must match the requested field kind.")
    component = frames[0]["component"]
    if any(frame["component"] != component for frame in frames):
        raise ValueError("All frames must show the same component.")
    if any(a["time"] > b["time"] for a, b in zip(frames, frames[1:])):
        raise ValueError("frames must be in chronological order.")
    maximum = max(frame["maximum"] for frame in frames)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "png": output_dir / f"fdtd_3d_{kind}.png",
        "gif": output_dir / f"fdtd_3d_{kind}.gif",
        "pdf": output_dir / f"fdtd_3d_{kind}.pdf",
    }
    import matplotlib.pyplot as plt
    # Use the exact slice coordinates recorded with the field data.
    plot_result = dict(result)
    if "slice_positions" in frames[0]:
        plot_result["slice_positions"] = frames[0]["slice_positions"]
    with plt.rc_context(SCIENTIFIC_STYLE):
        view = field_view(plot_result, maximum, kind, component)
    fig = view["figure"]
    from matplotlib.animation import FuncAnimation, PillowWriter
    import matplotlib.pyplot as plt

    try:
        with TemporaryDirectory(prefix=".render-", dir=output_dir) as temporary:
            temporary = Path(temporary)
            animation = FuncAnimation(
                fig, draw_frame, frames=frames, fargs=(view,),
                interval=1000 / fps, blit=False, repeat=True,
            )
            if on_progress is not None:
                on_progress(0, len(frames))
            animation.save(
                temporary / paths["gif"].name, writer=PillowWriter(fps=fps), dpi=90,
                progress_callback=(lambda i, total: on_progress(i + 1, total))
                if on_progress is not None else None,
            )
            draw_frame(frames[-1], view)
            save_figure(fig, temporary / paths["png"].name, material=result)
            for path in paths.values():
                (temporary / path.name).replace(path)
    finally:
        plt.close(fig)
    return paths


@scientific_plot
def save_final_comparison(pml, reference, output_dir=None):
    """Save final Ez slices on matching native Yee points in the physical box.

    Inputs are the two solver results from run_simulations. Uses the xy
    slice nearest z=0, a shared linear color scale, and no spatial averaging.
    Returns the PNG path. Does not modify fields or calculate an error norm.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    trim = pml["pml"]["cells"]
    nx, ny, nz = pml["cells"]
    k = trim + np.argmin(np.abs(pml["centers"][2][trim:nz-trim]))
    padding = reference["padding_cells"]
    small = pml["electric"][2][trim:nx-trim+1, trim:ny-trim+1, k]
    large = reference["electric"][2][
        padding+trim:padding+nx-trim+1,
        padding+trim:padding+ny-trim+1, padding+k,
    ]
    x = pml["nodes"][0][trim:nx-trim+1]
    y = pml["nodes"][1][trim:ny-trim+1]
    maximum = max(float(np.max(np.abs(small))), float(np.max(np.abs(large))), 1e-30)
    colors = LinearSegmentedColormap.from_list(
        "signed_field", ["#2166AC", "#F7F7F7", "#B2182B"], N=257,
    )
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    for ax, values, title in zip(axes, (small, large), (boundary_label(pml), "Reference")):
        image = ax.pcolormesh(x, y, values.T, shading="nearest",
                              cmap=colors, vmin=-maximum, vmax=maximum)
        ax.set(title=title, xlabel="$x$", ylabel="$y$",
               xlim=pml["physical_bounds"][0], ylim=pml["physical_bounds"][1],
               aspect="equal")
    fig.colorbar(image, ax=axes, label="Ez", format="%.2g")
    fig.suptitle(f"t = {pml['time']:.3f} | z = {pml['centers'][2][k]:.3g}")
    if output_dir is None:
        output_dir = Path(__file__).resolve().parents[1] / "outputs"
    path = Path(output_dir) / "pml_reference_final.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    save_figure(fig, path, material=pml)
    plt.close(fig)
    return path


@scientific_plot
def save_error_norms(times, absolute_E, absolute_H, reference_E, reference_H, output_dir=None, *, material_note=None, boundary=None):
    """Save error/reference norms on log axes, separately for E and H.

    D_F(t) = ||F_pml(t) - F_ref(t)||_2; A_F(t) = ||F_ref(t)||_2.
    Inputs are the unweighted native-Yee norms in the physical domain.
    Zero/nonfinite values are gaps, not replaced with an artificial floor.
    Returns the PNG path; does not change the input arrays.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharex=True,
                                 layout="constrained")
        for ax, kind, difference, reference in zip(
                axes, ("E", "H"), (absolute_E, absolute_H), (reference_E, reference_H)):
            for values, label, color, style in (
                    (difference, "Error", COLORS[1], "-"),
                    (reference, "Reference", COLORS[0], "--")):
                values = np.asarray(values)
                values = np.where(np.isfinite(values) & (values > 0), values, np.nan)
                ax.plot(times, values, label=label, color=color, linestyle=style)
            ax.set(yscale="log", xlabel="Time $t$ (solver units)", ylabel="Discrete $L^2$ norm", title=kind)
            ax.grid(alpha=0.2)
            ax.legend()
        fig.suptitle(f"{boundary_label(boundary)} vs reference field")
        if output_dir is None:
            output_dir = Path(__file__).resolve().parents[1] / "outputs"
        path = Path(output_dir) / "pml_error_norms.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, material=material_note)
        plt.close(fig)
    return path


@scientific_plot
def save_error_history(times, error_E, error_H, output_dir=None, *, material_note=None, boundary=None):
    """Save peak-normalized L2 errors versus solver time; NaNs are gaps."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        ax.plot(times, error_E, color=COLORS[0], label="E")
        ax.plot(times, error_H, color=COLORS[1], linestyle="--", label="H")
        ax.set(xlabel="Time $t$ (solver units)", ylabel="Peak-normalized $L^2$ error", title=f"{boundary_label(boundary)} vs reference")
        ax.ticklabel_format(axis="y", style="sci", scilimits=(-2, 2))
        ax.grid(alpha=0.2)
        ax.legend()
        if not np.all(np.isfinite(error_E)) or not np.all(np.isfinite(error_H)):
            ax.text(0.02, 0.96, "Undefined: zero reference peak", transform=ax.transAxes,
                    va="top", fontsize=9)
        if output_dir is None:
            output_dir = Path(__file__).resolve().parents[1] / "outputs"
        path = Path(output_dir) / "pml_error_history.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, material=material_note)
        plt.close(fig)
    return path


@scientific_plot
def save_current_spectrum(times, waveform, frequency, spectrum, output_dir=None, f_max=None,
                          energy_fraction=None, cutoff_frequency=None, energy_target=0.99):
    """Save g(t), Fourier magnitude and optionally cumulative spectral energy.

    waveform is (N,); spectrum is complex (Nf,), scaled by the sampling dt.
    Frequency is cycles per solver time unit; magnitude has units g*time.
    f_max limits only the displayed range, not the computed transform.
    energy_fraction is (Nf,), normalized using the entire computed band.
    cutoff_frequency marks the requested energy_target fraction.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if f_max is not None and (not np.isfinite(f_max) or f_max <= 0):
        raise ValueError("f_max must be positive and finite, or None.")
    with plt.rc_context(SCIENTIFIC_STYLE):
        panels = 2 if energy_fraction is None else 3
        fig, axes = plt.subplots(1, panels, figsize=(5 * panels, 4.2), layout="constrained")
        left, right = axes[:2]
        left.plot(times, waveform, color=COLORS[0])
        left.set(xlabel="Time $t$ (solver units)", ylabel=r"$g(t)$")
        right.plot(frequency, np.abs(spectrum), color=COLORS[1])
        right.set(xlabel=r"$f$ (cycles / time unit)", ylabel=r"$|\widehat{g}(f)|$")
        right.set_xlim(0, frequency[-1] if f_max is None else min(f_max, frequency[-1]))
        right.set_ylim(bottom=0)
        if energy_fraction is not None:
            energy_ax = axes[2]
            energy_ax.plot(frequency, 100 * energy_fraction, color=COLORS[2])
            energy_ax.axhline(100 * energy_target, color="#53616D", linestyle=":",
                              label=f"Target: {100 * energy_target:g}%")
            energy_ax.set(xlabel=r"$f$ (cycles / time unit)",
                          ylabel="Retained energy [%]", xlim=right.get_xlim(), ylim=(0, 101))
            energy_ax.grid(alpha=0.2)
            if cutoff_frequency is not None:
                for ax in (right, energy_ax):
                    ax.axvline(cutoff_frequency, color=COLORS[0], linestyle="--",
                               label=f"{100 * energy_target:g}% cutoff: {cutoff_frequency:.4g}")
                    ax.legend(fontsize="small")
        left.grid(alpha=0.2)
        right.grid(alpha=0.2)
        if output_dir is None:
            output_dir = Path(__file__).resolve().parents[1] / "outputs"
        path = Path(output_dir) / "current_spectrum.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, show_material=False)
        plt.close(fig)
    return path


@scientific_plot
def save_exterior_fields(exterior, output_dir=None):
    """Save reconstructed Ex/Ey/Ez and Hx/Hy/Hz versus observation time.

    exterior contains times (Nt,), electric/magnetic (Nt,3), and point (3,).
    Plot the signed Cartesian components, not field magnitude or surface data.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True, layout="constrained")
        for ax, key, label in zip(axes, ("electric", "magnetic"), ("E", "H")):
            for component, (name, color) in enumerate(zip("xyz", (COLORS[0], COLORS[1], COLORS[2]))):
                ax.plot(exterior["times"], exterior[key][:, component], color=color,
                        linestyle=("-", "--", ":")[component], label=rf"${label}_{{{name}}}$")
            ax.set_ylabel(rf"$\mathbf{{{label}}}$")
            ax.legend(ncols=3)
            ax.grid(alpha=0.2)
            ax.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3))
        axes[-1].set_xlabel("Time $t$ (solver units)")
        coordinates = ", ".join(f"{value:g}" for value in exterior["point"])
        axes[0].set_title(rf"Exterior field | $\mathbf{{x}}=({coordinates})$ | " + boundary_label(exterior))
        if output_dir is None:
            output_dir = Path(__file__).resolve().parents[1] / "outputs" / "near_to_far_field"
        path = Path(output_dir) / "near_to_far_field.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, material=exterior)
        plt.close(fig)
    return path


@scientific_plot
def save_reconstruction_error(comparison, output_dir=None, log_decades=8, reference_label="FDTD"):
    """Save pointwise vector errors against a reference field (E and H).

    Input: comparison dictionary. Top: D_F(t)/max_t |F_reference(t)|.
    Bottom: D_F(t)=|F_rec-F_reference| and |F_reference| on log axes.
    These are vector norms at one point, not spatial L2 norms.
    Zero log values are gaps; no artificial floor or shifted times are used.
    log_decades limits only the displayed range below the largest norm;
    use None to show all positive values, including tiny early-time tails.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    times = comparison["times"]
    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, layout="constrained")
        for column, label in enumerate(("E", "H")):
            ax = axes[0, column]
            relative = comparison["peak_normalized_" + label]
            ax.plot(times, relative, color=COLORS[1])
            ax.set(title=rf"$\mathbf{{{label}}}$", ylabel="Peak-normalized error", ylim=(0, None))
            ax.ticklabel_format(axis="y", style="sci", scilimits=(-2, 2))
            if not np.isfinite(relative).any():
                ax.text(.04, .9, "Undefined: zero reference", transform=ax.transAxes)
            ax.grid(alpha=.2)

            ax = axes[1, column]
            for key, name, color, style in (
                    ("absolute_", "Error", COLORS[1], "-"),
                    ("reference_norm_", reference_label, COLORS[0], "--")):
                values = comparison[key + label]
                values = np.where(np.isfinite(values) & (values > 0), values, np.nan)
                ax.plot(times, values, label=name, color=color, linestyle=style)
            ax.set(yscale="log", xlabel="Time $t$ (solver units)", ylabel="Vector norm")
            maximum = max(comparison["absolute_" + label].max(),
                          comparison["reference_norm_" + label].max())
            if log_decades is not None and maximum > 0:
                ax.set_ylim(maximum * 10.0**(-log_decades), 2*maximum)
            ax.legend()
            ax.grid(alpha=.2)
        coordinates = ", ".join(f"{value:g}" for value in comparison["point"])
        grid_note = rf" | $N={int(comparison['grid_n'])}$" if "grid_n" in comparison else ""
        title = rf"Reconstruction vs {reference_label} | $\mathbf{{x}}=({coordinates})$" + grid_note
        sampling = sphere_sampling_label(comparison) if "grid_n" in comparison else ""
        fig.suptitle("\n".join(filter(None, (title, sampling, boundary_label(comparison)))))
        if output_dir is None:
            output_dir = Path(__file__).resolve().parents[1] / "outputs" / "near_to_far_field"
        path = Path(output_dir) / "reconstruction_error.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, material=comparison)
        plt.close(fig)
    return path


@scientific_plot
def save_dipole_comparison(comparison, output_dir, method_label="Integral"):
    """Overlay signed E/H; method_label names the reconstruction in the legend."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharex=True, layout="constrained")
        for row, (key, label) in enumerate((("electric", "E"), ("magnetic", "H"))):
            for component, name in enumerate("xyz"):
                ax = axes[row, component]
                ax.plot(comparison["times"], comparison[key][:, component],
                        color=COLORS[1], label=method_label)
                if "probe_" + key in comparison:
                    ax.plot(comparison["times"], comparison["probe_" + key][:, component],
                            color=COLORS[2], linestyle=":", label="FDTD")
                ax.plot(comparison["times"], comparison["reference_" + key][:, component],
                        color=COLORS[0], linestyle="--", label="Exact")
                ax.set_ylabel(rf"${label}_{name}$")
                ax.grid(alpha=.2)
                ax.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3))
                if row == 1:
                    ax.set_xlabel("Time $t$ (solver units)")
        axes[0, 0].legend()
        coordinates = ", ".join(f"{value:g}" for value in comparison["point"])
        grid_note = rf" | $N={int(comparison['grid_n'])}$" if "grid_n" in comparison else ""
        title = rf"Electric dipole | $\mathbf{{x}}=({coordinates})$" + grid_note
        sampling = sphere_sampling_label(comparison) if "grid_n" in comparison else ""
        fig.suptitle("\n".join(filter(None, (title, sampling, boundary_label(comparison)))))
        path = Path(output_dir) / "dipole_fields.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, material=comparison)
        plt.close(fig)
    return path


@scientific_plot
def save_fdtd_dipole_error(comparison, output_dir):
    """Show sphere and point errors against exact fields, keeping norms separate."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, layout="constrained")
        for column, field in enumerate(("E", "H")):
            axes[0, column].plot(comparison["times"], comparison["surface_peak_normalized_"+field],
                                 color=COLORS[2], label="FDTD surface")
            for prefix, name, color, style in (("probe_", "FDTD probe", COLORS[2], ":"),
                                                ("", "Integral", COLORS[1], "-")):
                axes[1, column].plot(comparison["times"], comparison[prefix+"peak_normalized_"+field],
                                     color=color, linestyle=style, label=name)
            axes[0, column].set_title(field)
            axes[0, column].set_ylabel("Surface error")
            axes[1, column].set(xlabel="Time $t$ (solver units)", ylabel="Point error")
        for ax in axes.flat:
            ax.set_ylim(bottom=0)
            ax.ticklabel_format(axis="y", style="sci", scilimits=(-2, 2))
            ax.grid(alpha=.2)
            ax.legend()
        title = rf"FDTD vs exact | $N={int(comparison['grid_n'])}$ | Peak-normalized errors"
        fig.suptitle("\n".join(filter(None, (title, sphere_sampling_label(comparison), boundary_label(comparison)))))
        path = Path(output_dir)/"fdtd_dipole_error.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_figure(fig, path, material=comparison)
        plt.close(fig)
    return path


@scientific_plot
def save_sphere_samples(sphere, output_dir=None):
    """Draw sphere sample positions, source support and physical box.

    sphere is geometry from field_extraction.sphere_points/extract_sphere.
    Optional material_center and material_radius describe a dielectric sphere.
    The title gives the angular sample counts and the radius.
    Saves PNG and PDF, and returns the PNG path.
    """
    from itertools import product, combinations
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, Rectangle
    from matplotlib.ticker import MaxNLocator

    points = sphere["points"]
    center = sphere["center"]
    radius = float(sphere["radius"])
    bounds = sphere["physical_bounds"]
    probe = sphere.get("validation_point")
    # Thin dense latitude/longitude grids for the drawing only.
    _, ring_counts = np.unique(points[:, 2], return_counts=True)
    uniform_rings = ring_counts[0] > 1 and np.all(ring_counts == ring_counts[0])
    shown = points
    if len(points) > 1500:
        if uniform_rings:
            rings = points.reshape(len(ring_counts), int(ring_counts[0]), 3)
            rows = np.linspace(0, len(rings)-1, min(len(rings), 24), dtype=int)
            n_cols = min(rings.shape[1], 48)
            cols = np.arange(n_cols) * rings.shape[1] // n_cols
            shown = rings[rows[:, None], cols].reshape(-1, 3)
        else:
            shown = points[np.linspace(0, len(points)-1, 1500, dtype=int)]
    sample_label = f"Sphere samples ({len(shown):,} shown)" if len(shown) < len(points) else "Sphere samples"
    n_theta, n_phi = sphere.get("n_theta"), sphere.get("n_phi")
    if (n_theta is None or n_phi is None) and uniform_rings:
        n_theta, n_phi = len(ring_counts), ring_counts[0]
    title = rf"Extraction sphere  |  $R={radius:.4g}$  |  {len(points):,} samples"
    if n_theta is not None and n_phi is not None:
        title += "\n" + rf"$N_\theta={int(n_theta)},\quad N_\phi={int(n_phi)}$"
    cells = sphere.get("cells")
    if cells is not None:
        title += "\n" + r"$N_x\times N_y\times N_z=" + r"\times".join(str(int(n)) for n in cells) + "$"
    theta, phi = np.meshgrid(np.linspace(0, np.pi, 25), np.linspace(0, 2*np.pi, 48))
    directions = np.array([np.sin(theta)*np.cos(phi),
                           np.sin(theta)*np.sin(phi), np.cos(theta)])
    a = sphere["source_radius"]
    source = np.asarray(center)[:, None, None] + a*directions
    fig, ax = plt.subplots(figsize=(6.1, 6.1), layout="constrained",
                           subplot_kw={"projection": "3d", "computed_zorder": False})
    try:
        material_handle = None
        if "material_radius" in sphere:
            material_center = np.asarray(sphere["material_center"])
            material_radius = float(sphere["material_radius"])
            material = material_center[:, None, None] + material_radius*directions
            ax.plot_surface(*material, color=COLORS[2], alpha=.32, linewidth=0, zorder=1.5)
            material_handle = Patch(facecolor=COLORS[2], alpha=.45,
                                    label=rf"Dielectric sphere ($r={material_radius:g}$)")
        ax.scatter(*shown.T, s=5, color=COLORS[0], linewidths=0,
                   alpha=.65, depthshade=False, label=sample_label, zorder=2)
        if a > 0:
            ax.plot_surface(*source, color=COLORS[1], alpha=.8, linewidth=0, zorder=3)
        ax.scatter(*center, s=24, color=COLORS[1], depthshade=False,
                   label="Source support" if a > 0 else "Point source", zorder=3)
        corners = np.array(list(product(*bounds)))
        for v, w in combinations(corners, 2):
            if np.count_nonzero(v != w) == 1:
                ax.plot(*np.stack((v, w)).T, color="#404040", linewidth=.85, zorder=1)
        if probe is not None:
            ax.scatter(*probe, marker="s", s=26, color=COLORS[3],
                       depthshade=False, label="Validation probe", zorder=4)
        handles, _ = ax.get_legend_handles_labels()
        if material_handle is not None:
            handles.insert(1, material_handle)
        ax.legend(handles=handles, loc="upper left", markerscale=1.5)
        ax.set(xlabel="$x$", ylabel="$y$", zlabel="$z$", xlim=bounds[0], ylim=bounds[1],
               zlim=bounds[2], title=title)
        ax.set_box_aspect(bounds[:, 1] - bounds[:, 0], zoom=.82)
        ax.view_init(elev=24, azim=105)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_major_locator(MaxNLocator(4, prune="both"))
            axis.pane.fill = False
        ax.grid(False)
        frame = Rectangle((0, 0), 1, 1, transform=ax.transAxes, fill=False,
                          edgecolor=SCIENTIFIC_STYLE["axes.edgecolor"],
                          lw=SCIENTIFIC_STYLE["axes.linewidth"], zorder=10)
        frame.set_in_layout(False)
        fig.add_artist(frame)
        if output_dir is None:
            output_dir = Path(__file__).resolve().parents[1] / "outputs"
        path = Path(output_dir) / "sphere_samples.png"
        save_figure(fig, path, show_material=False)
    finally:
        plt.close(fig)
    return path


@scientific_plot
def save_dielectric_geometry(vertices, faces, physical_bounds, source_center,
                             source_radius, path, *, material_note=None):
    """Save a mesh/source preview inside the physical box (display only)."""
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    from itertools import product

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(SCIENTIFIC_STYLE):
        fig = plt.figure(figsize=(7, 7))
        ax = fig.add_subplot(111, projection="3d")
        surface = Poly3DCollection(vertices[faces], facecolor="orange",
                                   edgecolor="none", alpha=0.8)
        ax.add_collection3d(surface)
        corners = np.array(list(product(*physical_bounds)))
        for i, first in enumerate(corners):
            for second in corners[i + 1:]:
                if np.count_nonzero(first != second) == 1:
                    ax.plot(*np.array([first, second]).T, color="#73808C", linewidth=0.7)
        theta = np.linspace(0, np.pi, 16)
        phi = np.linspace(0, 2 * np.pi, 24)
        x = source_center[0] + source_radius * np.outer(np.sin(theta), np.cos(phi))
        y = source_center[1] + source_radius * np.outer(np.sin(theta), np.sin(phi))
        z = source_center[2] + source_radius * np.outer(np.cos(theta), np.ones_like(phi))
        ax.plot_surface(x, y, z, color="red", alpha=0.7)
        ax.set(xlim=physical_bounds[0], ylim=physical_bounds[1], zlim=physical_bounds[2],
               xlabel="$x$", ylabel="$y$", zlabel="$z$", title="Bunny + source | physical domain")
        ax.set_box_aspect(np.diff(physical_bounds, axis=1).ravel())
        fig.tight_layout()
        save_figure(fig, path, material=material_note)
        plt.close(fig)
    return path


def sample_e_magnitude(electric, centers, max_points=32):
    """Display-only |E| at common cell centers, then subsample each axis.

    Average native Yee components first: |E|=sqrt(Ex**2+Ey**2+Ez**2).
    Returns coordinate axes and a float32 magnitude array. Solver data unchanged.
    """
    if max_points < 2:
        raise ValueError('max_points must be at least 2.')
    indices = [np.unique(np.linspace(0, len(q)-1, min(len(q), max_points)).astype(int))
               for q in centers]
    selection = np.ix_(*indices)
    components = cell_center_fields(electric, 'E')
    magnitude = np.sqrt(sum(component[selection]**2 for component in components))
    return tuple(q[i] for q, i in zip(centers, indices)), magnitude.astype(np.float32)


def save_e_magnitude(result, axes, frames, path):
    """Offline, rotatable |E| volume with time slider and fixed global scale.

    Frames are (time, magnitude) pairs on the same display axes. Transparent
    nested isosurfaces show magnitude only, not direction or wave trajectories.
    Fixed log1p display mapping reveals weak fields; the colorbar shows |E|.
    Values below 0.01% of the sampled space-time peak are hidden, not zero.
    """
    import plotly.graph_objects as go
    from itertools import product

    if not frames:
        raise ValueError('At least one frame is required.')
    peak = max(float(values.max()) for _, values in frames)
    scale = max(peak, 1e-30)
    # Fixed across all times; invert this mapping for the colorbar labels.
    floor = scale * 1e-4
    log_range = np.log1p(scale / floor)
    def display(values):
        return np.log1p(values / floor) / log_range
    ticks = np.linspace(0, 1, 5)
    x, y, z = np.meshgrid(*axes, indexing='ij')
    # Start at the strongest recorded frame so opening the file is informative.
    initial = int(np.argmax([values.max() for _, values in frames]))
    volume = go.Volume(
        x=x.ravel(), y=y.ravel(), z=z.ravel(), value=display(frames[initial][1]).ravel(),
        isomin=np.log(2)/log_range, isomax=1, cmin=0, cmax=1,
        colorscale='Inferno', opacity=.12, surface_count=18,
        caps=dict(x_show=False, y_show=False, z_show=False),
        colorbar=dict(title='|E| (log)', tickvals=ticks,
                      ticktext=[f'{floor*np.expm1(t*log_range):.2g}' for t in ticks]), name='|E|', hoverinfo='skip')
    fig = go.Figure(volume)
    for bounds, name, color in [(result['bounds'], 'Box', 'gray'),
                                (result.get('physical_bounds', result['bounds']),
                                 'Physical domain', 'cyan')]:
        corners = np.array(list(product(*bounds)))
        lines = []
        for i, first in enumerate(corners):
            for second in corners[i+1:]:
                if np.count_nonzero(first != second) == 1:
                    lines.extend([first, second, [None, None, None]])
        lines = np.array(lines, dtype=object)
        fig.add_trace(go.Scatter3d(x=lines[:, 0], y=lines[:, 1], z=lines[:, 2],
                                  mode='lines', line=dict(color=color, width=2),
                                  name=name, hoverinfo='skip'))
    fig.frames = [go.Frame(name=str(i), traces=[0],
                          data=[go.Volume(value=display(values).ravel())],
                          layout=dict(title=dict(text=f'|E| · t = {time:.4g}')))
                  for i, (time, values) in enumerate(frames)]
    immediate = dict(mode='immediate', frame=dict(duration=0, redraw=True),
                     transition=dict(duration=0))
    steps = [dict(method='animate', label=f'{time:.3g}', args=[[str(i)], immediate])
             for i, (time, _) in enumerate(frames)]
    scene = dict(aspectmode='data', dragmode='orbit', uirevision='fixed-camera',
                 bgcolor='black')
    for d, axis in enumerate('xyz'):
        scene[axis+'axis'] = dict(title=axis, range=result['bounds'][d].tolist(),
                                  showbackground=False, gridcolor='#333333')
    fig.update_layout(
        template='plotly_dark', paper_bgcolor='black', scene=scene,
        title=f'|E| · t = {frames[initial][0]:.4g}',
        margin=dict(l=0, r=0, t=65, b=110),
        legend=dict(x=0, y=1),
        annotations=[dict(text=material_label(result).replace('$', ''), x=.5, y=-.12, xref='paper', yref='paper', showarrow=False),
                     dict(text='Drag: rotate · Scroll: zoom · Fixed scale · Below 0.01% peak hidden',
                          x=.5, y=1.04, xref='paper', yref='paper', showarrow=False)],
        sliders=[dict(active=initial, steps=steps, currentvalue=dict(prefix='t = '),
                      pad=dict(t=35))],
        updatemenus=[dict(type='buttons', direction='left', x=.05, xanchor='left', y=-.12, buttons=[
            dict(label='Play', method='animate', args=[None, dict(
                fromcurrent=True, frame=dict(duration=150, redraw=True),
                transition=dict(duration=0))]),
            dict(label='Pause', method='animate', args=[[None], immediate])])])
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(path, include_plotlyjs=True, auto_play=False,
                   config=dict(scrollZoom=True, displaylogo=False))
    return path
