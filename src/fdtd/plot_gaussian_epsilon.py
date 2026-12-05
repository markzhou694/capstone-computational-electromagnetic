"""Compare the raw permittivity with the material used by FDTD on its Ex grid.

Run directly to use fdtd_3d's current material, Gaussian width and grid.
Pass --cells to override the preview resolution or --show to rotate.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

import fdtd_3d
from figure_style import save_figure, scientific_plot
from yee_solver import sample_material

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs" / "gaussian_epsilon"


def sample_epsilon(cells=None, *, settings=None):
    """Return native Ex axes, raw epsilon, and the solver's epsilon on those axes."""
    if settings is None:
        settings = fdtd_3d.get_simulation_settings()
    if cells is None:
        cells = (fdtd_3d.configure_grid(settings, apply=False)["cells"]
                 if fdtd_3d.AUTO_GRID else settings["cells"])
    if isinstance(cells, (int, np.integer)):
        cells = (cells, cells, cells)
    if len(cells) != 3 or any(not isinstance(n, (int, np.integer)) or n < 2 for n in cells):
        raise ValueError("Provide at least two cells along each of the three axes.")
    x, y, z = [np.linspace(lo, hi, n + 1) for (lo, hi), n in zip(settings["bounds"], cells)]
    axes = ((x[:-1] + x[1:]) / 2, y, z)
    xyz = np.meshgrid(*axes, indexing="ij", sparse=True)
    raw = sample_material(fdtd_3d.epsilon, [xyz], "epsilon")[0]
    material = settings["epsilon"]
    active = raw if material is fdtd_3d.epsilon else sample_material(material, [xyz], "epsilon")[0]
    return axes, raw, active


def draw_cutaway(ax, axes, values, mask, cut, colors):
    """Draw exposed voxel faces, colored by their actual permittivity."""
    spacing = np.array([axis[1] - axis[0] for axis in axes])
    visible = mask & ~cut
    padded = np.pad(visible, 1)
    polygons, face_colors = [], []
    for dim in range(3):
        for side in (-1, 1):
            neighbor = [slice(1, -1)] * 3
            neighbor[dim] = slice(0, -2) if side == -1 else slice(2, None)
            indices = np.nonzero(visible & ~padded[tuple(neighbor)])
            if not indices[0].size:
                continue
            centers = np.column_stack([axis[idx] for axis, idx in zip(axes, indices)])
            offsets = np.zeros((4, 3))
            offsets[:, dim] = side
            offsets[:, (dim + 1) % 3] = (-1, 1, 1, -1)
            offsets[:, (dim + 2) % 3] = (-1, -1, 1, 1)
            polygons.append(centers[:, None, :] + offsets * spacing / 2)
            face_colors.append(colors.to_rgba(values[indices]))
    if polygons:
        surface = Poly3DCollection(np.concatenate(polygons), facecolors=np.concatenate(face_colors),
                                   edgecolors=(0, 0, 0, 0.12), linewidths=0.15)
        surface.set_rasterized(True)
        ax.add_collection3d(surface)


@scientific_plot
def plot_comparison(axes, raw, smooth, sigma):
    background = fdtd_3d.DEFAULT_EPSILON
    contrast = np.max(np.abs(raw - background))
    # Hide background and the very weak Gaussian tail for display only.
    threshold = 0.05 * contrast
    masks = [np.abs(values - background) > threshold for values in (raw, smooth)]
    occupied = np.nonzero(masks[0] | masks[1])
    limits = []
    for axis, idx in zip(axes, occupied):
        lo, hi = (axis[idx.min()], axis[idx.max()]) if idx.size else (axis[0], axis[-1])
        padding = max((hi - lo) * 0.07, axis[1] - axis[0])
        limits.append((lo - padding, hi + padding))
    center = [(lo + hi) / 2 for lo, hi in limits]
    x, y, z = np.meshgrid(*axes, indexing="ij", sparse=True)
    if fdtd_3d.MATERIAL_SHAPE == "ghost_face":
        # A front-facing section exposes the eyes and mouth in the sampled data.
        front = center[1]
        cut = y < front
        if limits[1][0] < front < limits[1][1]:
            limits[1] = (front - (axes[1][1] - axes[1][0]), limits[1][1])
        elevation, azimuth = 8, -79
    else:
        cut = (x >= center[0]) & (y <= center[1]) & (z >= center[2])
        elevation = 40 if fdtd_3d.MATERIAL_SHAPE == "donut" else 24
        azimuth = -54
    source = fdtd_3d.CUSTOM_CENTER
    for dim, (lo, hi) in enumerate(limits):
        margin = 0.05 * (hi - lo)
        limits[dim] = (min(lo, source[dim] - margin), max(hi, source[dim] + margin))
    low = min(background, raw.min(), smooth.min())
    high = max(background, raw.max(), smooth.max())
    colors = ScalarMappable(norm=Normalize(low, high), cmap="viridis")
    fig = plt.figure(figsize=(7.2, 3.65))
    panels = [fig.add_axes((left, 0.24, 0.44, 0.60), projection="3d")
              for left in (0.025, 0.525)]
    nx, ny, nz = len(axes[0]), len(axes[1]) - 1, len(axes[2]) - 1
    mesh = f"{nx}^3" if nx == ny == nz else rf"{nx}\times{ny}\times{nz}"
    material = fdtd_3d.MATERIAL_SHAPE.replace("_", " ").capitalize()
    fig.suptitle(rf"{material}  (${mesh}$ Yee cells)", fontsize=12, y=0.965)
    for ax, values, mask, title in zip(panels, (raw, smooth), masks,
                                       ("Raw", rf"After smoothing ($\sigma_\varepsilon={sigma:g}$)")):
        draw_cutaway(ax, axes, values, mask, cut, colors)
        ax.plot(*source, marker="o", markersize=4, color="#bd3035",
                markeredgecolor="white", markeredgewidth=0.6, zorder=8)
        ax.text(*source, r"$\;\mathbf{J}$", color="#981d26", fontsize=9,
                ha="left", va="top", zorder=9)
        if not np.any(mask) and np.all(values == background):
            ax.text2D(0.5, 0.5, rf"Uniform $\varepsilon={background:g}$",
                      transform=ax.transAxes, ha="center")
        ax.set(xlim=limits[0], ylim=limits[1], zlim=limits[2],
               xlabel="$x$", ylabel="$y$", zlabel="$z$")
        ax.set_title(title, fontsize=10, pad=1)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_major_locator(MaxNLocator(nbins=3))
            axis.label.set_fontsize(9)
            axis.labelpad = 0
        ax.set_box_aspect([hi - lo for lo, hi in limits])
        ax.view_init(elev=elevation, azim=azimuth)
        if fdtd_3d.MATERIAL_SHAPE == "ghost_face":
            ax.set_yticks([front])
        ax.tick_params(pad=0, labelsize=8)
    frame = Rectangle((0.002, 0.002), 0.996, 0.996, transform=fig.transFigure,
                      fill=False, edgecolor="#262626", linewidth=0.8)
    fig.add_artist(frame)
    bar = fig.colorbar(colors, cax=fig.add_axes((0.30, 0.135, 0.40, 0.025)),
                       orientation="horizontal")
    bar.set_label(r"Permittivity $\varepsilon$", fontsize=9, labelpad=1)
    bar.ax.tick_params(labelsize=8, pad=1)
    if low == high:
        bar.set_ticks([low])
    return fig


def save_preview(cells=None, *, settings=None, output_dir=None, show=False):
    """Save PNG/PDF using the active fdtd_3d material, or an explicit study mesh."""
    sigma = fdtd_3d.EPSILON_SMOOTHING_SIGMA
    axes, raw, active = sample_epsilon(cells, settings=settings)
    fig = plot_comparison(axes, raw, active, sigma)
    counts = (len(axes[0]), len(axes[1]) - 1, len(axes[2]) - 1)
    grid = str(counts[0]) if len(set(counts)) == 1 else "x".join(map(str, counts))
    if output_dir is None:
        directory = OUTPUT_DIR
        if fdtd_3d.MATERIAL_SHAPE != "sphere":
            directory = directory / fdtd_3d.MATERIAL_SHAPE
        output_dir = directory / f"sigma_{sigma:g}"
    try:
        paths = save_figure(fig, Path(output_dir) / f"epsilon_N{grid}", show_material=False)
        if show:
            plt.show()
        return paths
    finally:
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shape", choices=fdtd_3d.MATERIAL_SHAPES, default=fdtd_3d.MATERIAL_SHAPE)
    parser.add_argument("--sigma", type=float, default=fdtd_3d.EPSILON_SMOOTHING_SIGMA,
                        help="Gaussian width in physical length units (default from fdtd_3d.py)")
    parser.add_argument("--cells", type=int, help="override the FDTD grid for display (cells per axis)")
    parser.add_argument("--show", action="store_true", help="open the rotatable figure")
    args = parser.parse_args()
    if args.cells is not None and args.cells < 2:
        parser.error("--cells must be at least 2")
    if not np.isfinite(args.sigma) or args.sigma < 0:
        parser.error("--sigma must be finite and nonnegative")
    original = fdtd_3d.MATERIAL_SHAPE, fdtd_3d.EPSILON_SMOOTHING_SIGMA
    try:
        fdtd_3d.MATERIAL_SHAPE = args.shape
        fdtd_3d.EPSILON_SMOOTHING_SIGMA = args.sigma
        for path in save_preview(args.cells, show=args.show):
            print(path)
    finally:
        fdtd_3d.MATERIAL_SHAPE, fdtd_3d.EPSILON_SMOOTHING_SIGMA = original


if __name__ == "__main__":
    main()
