"""Draw the Ex samples used by field_extraction.trilinear (no FDTD solve).

The illustrative local grid has h=1 and target y=(0.8,0.3,0.4).
Its two physical Yee cells share the face x=1. Ex is sampled at
x=0.5 and x=1.5, with four edge-midpoint samples on each plane.
Run this file to save a grayscale PNG, SVG, and numerical check JSON.
"""

import json
import os
from pathlib import Path
import sys
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "yee-demo-mpl"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC / "fdtd"))
from field_extraction import trilinear

OUTPUT = SRC / "outputs" / "yee_interpolation"
TARGET = np.array([0.8, 0.3, 0.4])


def check_actual_interpolator():
    """Call the existing helper on known scalar fields; return demo numbers."""
    nodes_x = np.array([0.0, 1.0, 2.0])
    xc = (nodes_x[:-1] + nodes_x[1:]) / 2
    nodes_y = nodes_z = np.array([0.0, 1.0])
    axes = (xc, nodes_y, nodes_z)  # Same Ex staggering as electric_axes[0].
    x, y, z = np.meshgrid(*axes, indexing="ij")
    result = trilinear(x, axes, TARGET[None, :])[0]  # Known field Ex(x,y,z)=x.
    np.testing.assert_allclose(result, TARGET[0], rtol=0, atol=2e-15)

    def multiaffine(x, y, z):
        return 1 + 2*x - 3*y + 4*z + x*y - 2*x*z + 3*y*z + x*y*z

    probes = np.array([TARGET, [0.5, 0.0, 0.0], [1.5, 1.0, 1.0],
                       [1.1, 0.7, 0.2], [0.55, 0.15, 0.85]])
    interpolated = trilinear(multiaffine(x, y, z), axes, probes)
    exact = multiaffine(*probes.T)
    np.testing.assert_allclose(interpolated, exact, rtol=0, atol=4e-15)

    u, v, w = TARGET - np.array([xc[0], nodes_y[0], nodes_z[0]])
    samples = []
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                weight = (u if di else 1-u) * (v if dj else 1-v) * (w if dk else 1-w)
                samples.append({"indices": [di, dj, dk],
                                "position": [float(xc[di]), float(nodes_y[dj]), float(nodes_z[dk])],
                                "weight": float(weight)})
    np.testing.assert_allclose(sum(s["weight"] for s in samples), 1, atol=2e-15)
    return {"description": "Illustrative local coordinates, not FDTD simulation output",
            "h": 1.0, "target": TARGET.tolist(), "Ex_axes": [a.tolist() for a in axes],
            "fractions": [float(u), float(v), float(w)], "samples": samples,
            "known_field": "Ex(x,y,z)=x", "actual_trilinear_result": float(result),
            "single_plane_bilinear_value": float(xc[0]),
            "multiaffine_max_absolute_error": float(np.max(np.abs(interpolated-exact)))}


def project(points):
    """Fixed oblique projection: x right, y back/up, z up; geometry is 3-D."""
    points = np.asarray(points)
    return np.stack((points[..., 0] + 0.38*points[..., 1],
                     points[..., 2] + 0.32*points[..., 1]), axis=-1)


def line3(ax, points, **kwargs):
    xy = project(points)
    ax.plot(xy[:, 0], xy[:, 1], **kwargs)


def draw_grid(ax, cells):
    """Draw physical cell edges, with a shared face at every integer x."""
    for x0 in range(cells + 1):
        line3(ax, [[x0, 0, 0], [x0, 1, 0], [x0, 1, 1],
                   [x0, 0, 1], [x0, 0, 0]], color="0.55", lw=1.25, zorder=1)
    for y in (0, 1):
        for z in (0, 1):
            line3(ax, [[0, y, z], [cells, y, z]], color="0.35", lw=1.4, zorder=1)
    for x0 in range(cells + 1):
        ax.text(x0, -0.10, str(x0), ha="center", va="top", fontsize=12)
    ax.text(cells + 0.13, -0.09, r"$x$", fontsize=15)
    # Small coordinate triad; no second grid is introduced.
    origin = np.array([-0.23, 0.94])
    for offset, label in (([0.22, 0], "$x$"), ([0.105, 0.10], "$y$"), ([0, 0.25], "$z$")):
        end = origin + offset
        ax.annotate("", end, origin, arrowprops={"arrowstyle": "->", "lw": 1.0})
        ax.text(*(end + [-0.015, 0.025]), label, fontsize=12, ha="center")


def draw_sample_plane(ax, x, filled):
    corners = [[x, 0, 0], [x, 1, 0], [x, 1, 1], [x, 0, 1]]
    ax.add_patch(Polygon(project(corners), closed=True, facecolor="0.95",
                         edgecolor="0.5", linestyle=(0, (3, 3)), lw=0.8, zorder=0))
    xy = project(corners)
    ax.scatter(xy[:, 0], xy[:, 1], s=66, facecolors="black" if filled else "white",
               edgecolors="black", linewidths=1.6, zorder=5)
    ax.text(x + 0.19, 1.45, rf"$x={x:g}$", fontsize=16, ha="center")


def draw_sphere_point(ax, two_planes):
    # A small sphere patch through TARGET, drawn only as a geometric cue.
    radius = 1.4
    for delta_y in np.linspace(-0.11, 0.11, 3):
        delta_z = np.linspace(-0.13, 0.13, 45)
        xs = TARGET[0]-radius + np.sqrt(radius**2-delta_y**2-delta_z**2)
        patch = np.column_stack((xs, np.full_like(xs, TARGET[1]+delta_y), TARGET[2]+delta_z))
        line3(ax, patch, color="0.72", lw=0.65, zorder=2)
    for delta_z in np.linspace(-0.13, 0.13, 3):
        delta_y = np.linspace(-0.11, 0.11, 45)
        xs = TARGET[0]-radius + np.sqrt(radius**2-delta_y**2-delta_z**2)
        patch = np.column_stack((xs, TARGET[1]+delta_y, np.full_like(xs, TARGET[2]+delta_z)))
        line3(ax, patch, color="0.72", lw=0.65, zorder=2)
    left = np.array([0.5, TARGET[1], TARGET[2]])
    right = np.array([1.5 if two_planes else TARGET[0], TARGET[1], TARGET[2]])
    line3(ax, [left, right], color="black", lw=1.15, ls=(0, (4, 3)), zorder=3)
    xy = project(TARGET)
    ax.scatter(*xy, s=155, marker="*", color="black", zorder=7)
    ax.annotate(r"球面点 $\mathbf{y}$", xy, xy + [0.12, 0.30], fontsize=14,
                ha="left", arrowprops={"arrowstyle": "-", "lw": 0.8}, zorder=8)


def draw_figure(check):
    plt.rcParams.update({"font.family": ["Heiti TC", "DejaVu Sans"],
                         "font.size": 13, "mathtext.fontset": "stix",
                         "axes.unicode_minus": False, "svg.fonttype": "path"})
    fig = plt.figure(figsize=(12.4, 8.0), facecolor="white")
    fig.text(0.5, 0.965, r"你的代码如何用 8 个 $E_x$ 样本插值", ha="center", fontsize=22)
    fig.text(0.5, 0.922, r"局部坐标示例：$h=1$，球面点 $\mathbf{y}=(0.8,\,0.3,\,0.4)$", ha="center", fontsize=14)

    left = fig.add_axes([0.025, 0.465, 0.38, 0.385])
    right = fig.add_axes([0.445, 0.465, 0.53, 0.385])
    for ax, cells in ((left, 1), (right, 2)):
        draw_grid(ax, cells)
        draw_sample_plane(ax, 0.5, filled=True)
        if cells == 2:
            draw_sample_plane(ax, 1.5, filled=False)
        draw_sphere_point(ax, two_planes=cells == 2)
        ax.set(xlim=(-0.36, cells+0.55), ylim=(-0.15, 1.62), aspect="equal")
        ax.axis("off")
    left.set_title(r"① 一个格子：4 个 $E_x$", fontsize=17, pad=14)
    right.set_title(r"② 取邻格的 4 个 $E_x$：共 8 个", fontsize=17, pad=14)
    left.text(0.5, -0.35, r"四个黑点的 $x$ 全部相同", ha="center", fontsize=13)
    right.text(0.5, -0.35, r"当前格子：$\mathtt{di}=0$", ha="center", fontsize=13)
    right.text(1.65, -0.35, r"相邻格子：$\mathtt{di}=1$", ha="center", fontsize=13)

    ax = fig.add_axes([0.10, 0.125, 0.80, 0.235])
    ax.set_title(r"只看 $x$ 坐标：目标 $x=0.8$ 位于两个采样平面之间", fontsize=16, pad=5)
    ax.axvspan(0, 1, ymin=0.34, ymax=0.66, color="0.95", zorder=0)
    ax.plot([0, 2], [0, 0], color="0.3", lw=1.25)
    for x in (0, 1, 2):
        ax.plot([x, x], [-0.07, 0.07], color="0.3", lw=1)
        ax.text(x, -0.15, str(x), ha="center", va="top", fontsize=12)
    ax.scatter([0.5], [0], s=85, color="black", zorder=4)
    ax.scatter([1.5], [0], s=85, facecolors="white", edgecolors="black", linewidths=1.7, zorder=4)
    ax.scatter([TARGET[0]], [0], s=160, marker="*", color="black", zorder=5)
    ax.text(0.5, 0.20, r"4 个点：$x=0.5$", ha="center", va="bottom", fontsize=14)
    ax.text(1.5, 0.20, r"4 个点：$x=1.5$", ha="center", va="bottom", fontsize=14)
    ax.text(TARGET[0], -0.17, r"$\mathbf{y}$：$x=0.8$", ha="center", va="top", fontsize=14)
    ax.text(0.5, -0.52, r"$x$ 方向权重：$1-u=0.7$", ha="center", fontsize=14)
    ax.text(1.5, -0.52, r"$x$ 方向权重：$u=0.3$", ha="center", fontsize=14)
    ax.set(xlim=(-0.12, 2.12), ylim=(-0.73, 0.55))
    ax.axis("off")
    fig.text(0.5, 0.088, r"field_extraction.py 第 75 行：$u=(0.8-0.5)/(1.5-0.5)=0.3$；每层再用 $v,w$ 分配权重。",
             ha="center", fontsize=13)
    fig.text(0.5, 0.037, rf"用原函数检查示例场 $E_x=x$：插值返回 ${check['actual_trilinear_result']:.1f}$，与目标点真值一致。",
             ha="center", fontsize=13)
    return fig


def main():
    check = check_actual_interpolator()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    fig = draw_figure(check)
    for extension in ("png", "svg"):
        path = OUTPUT / f"yee_ex_interpolation.{extension}"
        fig.savefig(path, dpi=180, facecolor="white", bbox_inches="tight", pad_inches=0.12)
        print(path)
    plt.close(fig)
    (OUTPUT / "interpolation_check.json").write_text(json.dumps(check, indent=2) + "\n")
    print(f"Actual trilinear output for Ex=x: {check['actual_trilinear_result']:.16g}")
    print(f"Multiaffine maximum absolute error: {check['multiaffine_max_absolute_error']:.3g}")


if __name__ == "__main__":
    main()
