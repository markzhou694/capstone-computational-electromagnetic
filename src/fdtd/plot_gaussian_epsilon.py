"""Compare raw and Gaussian-smoothed permittivity on the same 3D Ex grid.

Run directly for PNG/PDF output. Pass --sigma 0.04 to change the physical
Gaussian width, --cells 200 for a finer display grid, or --show to rotate.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

import fdtd_3d
from figure_style import save_figure, scientific_plot
from yee_solver import sample_material

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs" / "gaussian_epsilon"


def sample_epsilon(cells):
    """Return three 1D Ex coordinate arrays and two volumes indexed by (i,j,k)."""
    bounds = (fdtd_3d.X_RANGE, fdtd_3d.Y_RANGE, fdtd_3d.Z_RANGE)
    x, y, z = [np.linspace(lo, hi, cells + 1) for lo, hi in bounds]
    axes = ((x[:-1] + x[1:]) / 2, y, z)
    xyz = np.meshgrid(*axes, indexing="ij", sparse=True)
    raw = sample_material(fdtd_3d.epsilon, [xyz], "epsilon")[0]
    smooth = fdtd_3d.smoothed_epsilon(*xyz)
    return axes, raw, smooth


def draw_cutaway(ax, axes, values, mask, cut, colors):
    """Draw exposed voxel faces, colored by their actual permittivity."""
    spacing = np.array([axis[1] - axis[0] for axis in axes])
    visible = mask & ~cut
    padded = np.pad(visible, 1)
    cut_material = np.pad(mask & cut, 1)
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
            rgba = colors.to_rgba(values[indices])
            # Shade the outer shell; the exposed cut faces use the exact color scale.
            outer = ~cut_material[tuple(neighbor)][indices]
            rgba[outer, :3] *= (0.78, 0.88, 0.96)[dim]
            face_colors.append(rgba)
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
        # Show the background permittivity inside the eyes and mouth on the cut.
        cx, front, cz = fdtd_3d.SPHERE_CENTER
        cut = y < front
        section = np.searchsorted(axes[1], front)
        for j in (section - 1, section):
            if 0 <= j < len(axes[1]):
                distance_sq = (x[:, 0, :] - cx)**2 + (axes[1][j] - front)**2 + (z[0] - cz)**2
                for mask in masks:
                    mask[:, j, :] |= distance_sq < fdtd_3d.SPHERE_RADIUS**2
        if limits[1][0] < front < limits[1][1]:
            limits[1] = (front - (axes[1][1] - axes[1][0]), limits[1][1])
        elevation, azimuth = 8, -79
    else:
        cut = (x >= center[0]) & (y <= center[1]) & (z >= center[2])
        elevation, azimuth = 24, -54
    low = min(background, raw.min(), smooth.min())
    high = max(background, raw.max(), smooth.max())
    colors = ScalarMappable(norm=Normalize(low, high), cmap="viridis")
    fig, panels = plt.subplots(1, 2, subplot_kw={"projection": "3d"},
                               figsize=(9.5, 4.5), layout="constrained")
    for ax, values, mask, title in zip(panels, (raw, smooth), masks,
                                       ("Before smoothing", rf"After smoothing ($\sigma={sigma:g}$)")):
        draw_cutaway(ax, axes, values, mask, cut, colors)
        ax.set(xlim=limits[0], ylim=limits[1], zlim=limits[2],
               xlabel="$x$", ylabel="$y$", zlabel="$z$", title=title)
        ax.set_box_aspect([hi - lo for lo, hi in limits])
        ax.view_init(elev=elevation, azim=azimuth)
        if fdtd_3d.MATERIAL_SHAPE == "ghost_face":
            ax.set_yticks([front])
        ax.tick_params(pad=0)
    frame = Rectangle((0.002, 0.002), 0.996, 0.996, transform=fig.transFigure,
                      fill=False, edgecolor="#262626", linewidth=0.8)
    fig.add_artist(frame)
    bar = fig.colorbar(colors, ax=panels, shrink=0.72, pad=0.04)
    bar.set_label(r"Permittivity $\varepsilon$")
    if low == high:
        bar.set_ticks([low])
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shape", choices=fdtd_3d.MATERIAL_SHAPES, default=fdtd_3d.MATERIAL_SHAPE)
    parser.add_argument("--sigma", type=float, default=fdtd_3d.EPSILON_SMOOTHING_SIGMA,
                        help="Gaussian width in physical length units (default from fdtd_3d.py)")
    parser.add_argument("--cells", type=int, default=90, help="display cells per axis")
    parser.add_argument("--show", action="store_true", help="open the rotatable figure")
    args = parser.parse_args()
    if args.cells < 2:
        parser.error("--cells must be at least 2")
    if not np.isfinite(args.sigma) or args.sigma < 0:
        parser.error("--sigma must be finite and nonnegative")
    fdtd_3d.EPSILON_SMOOTHING_SIGMA = args.sigma
    fdtd_3d.MATERIAL_SHAPE = args.shape
    axes, raw, smooth = sample_epsilon(args.cells)
    fig = plot_comparison(axes, raw, smooth, args.sigma)
    directory = OUTPUT_DIR
    if args.shape != "sphere":
        directory = directory / args.shape
    directory = directory / f"sigma_{args.sigma:g}"
    for path in save_figure(fig, directory / f"epsilon_N{args.cells}", show_material=False):
        print(path)
    if args.show:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()
