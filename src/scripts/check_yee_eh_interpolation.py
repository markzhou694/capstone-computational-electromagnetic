"""Check all six native-Yee interpolants and illustrate the Hx stencil.

Run without an FDTD solve. Calls the existing trilinear and extract_sphere
functions on manufactured data, saves checks.json and a grayscale Hx diagram.
The diagram uses the same local h=1 target (0.8,0.3,0.4) as the Ex diagram.
"""

import json
from plot_yee_ex_interpolation import TARGET, OUTPUT, project, line3
import matplotlib.pyplot as plt
import numpy as np
import field_extraction as extraction

NAMES = ("Ex", "Ey", "Ez", "Hx", "Hy", "Hz")


def native_axes(nodes):
    """Return the six coordinate-axis tuples in Ex,Ey,Ez,Hx,Hy,Hz order."""
    x, y, z = nodes
    xc, yc, zc = [(axis[:-1] + axis[1:])/2 for axis in nodes]
    return ((xc, y, z), (x, yc, z), (x, y, zc),
            (x, yc, zc), (xc, y, zc), (xc, yc, z))


def stencil(axes, point):
    """Record the actual bracketing coordinates and eight tensor weights."""
    lower, fractions = [], []
    for axis, coordinate in zip(axes, point):
        i = np.searchsorted(axis, coordinate, side="right") - 1
        i = int(np.clip(i, 0, len(axis)-2))
        lower.append(i)
        fractions.append(float((coordinate-axis[i])/(axis[i+1]-axis[i])))
    i, j, k = lower
    u, v, w = fractions
    samples = []
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                weight = (u if di else 1-u)*(v if dj else 1-v)*(w if dk else 1-w)
                position = [float(axes[0][i+di]), float(axes[1][j+dj]), float(axes[2][k+dk])]
                samples.append({"offset": [di, dj, dk], "position": position, "weight": weight})
    np.testing.assert_allclose(sum(s["weight"] for s in samples), 1, atol=2e-15)
    assert all(s["weight"] >= 0 for s in samples)
    return {"axis_pairs": [axis[i:i+2].tolist() for axis, i in zip(axes, lower)],
            "fractions": fractions, "samples": samples}


def known_component(x, y, z, component):
    """Multiaffine data distinguish all six components; not a PDE solution."""
    q = component + 1
    return (q + (q+1)*x - (q+.5)*y + (2*q-.25)*z
            + .2*q*x*y - .3*q*x*z + .4*q*y*z + .1*q*x*y*z)


def check_six_components():
    """Verify known-data reproduction and the complete sphere-extraction path."""
    nodes = tuple(np.arange(-2.0, 3.0) for _ in range(3))
    axes_all = native_axes(nodes)
    rng = np.random.default_rng(7)
    probes = np.vstack((TARGET, rng.uniform(-1.4, 1.4, (64, 3))))
    rows = {}
    for component, (name, axes) in enumerate(zip(NAMES, axes_all)):
        xyz = np.meshgrid(*axes, indexing="ij")
        values = known_component(*xyz, component)
        result = extraction.trilinear(values, axes, probes)
        exact = known_component(*probes.T, component)
        error = float(np.max(np.abs(result-exact)))
        np.testing.assert_allclose(result, exact, rtol=0, atol=1e-13)
        constant = extraction.trilinear(np.ones_like(values), axes, probes)
        np.testing.assert_allclose(constant, 1, rtol=0, atol=2e-15)
        rows[name] = stencil(axes, TARGET)
        rows[name]["known_data_max_absolute_error"] = error

    center = np.asarray(extraction.fdtd_3d.CUSTOM_CENTER, dtype=float)
    radius = max(.325, 2*float(extraction.fdtd_3d.CUSTOM_RADIUS))
    half_width = max(1.0, 2*radius)
    sphere_nodes = tuple(center[d] + np.linspace(-half_width, half_width, 17) for d in range(3))
    sphere_axes = native_axes(sphere_nodes)
    fields = [known_component(*np.meshgrid(*axes, indexing="ij"), c)
              for c, axes in enumerate(sphere_axes)]
    data = {"nodes": sphere_nodes,
            "centers": tuple((a[:-1]+a[1:])/2 for a in sphere_nodes),
            "physical_bounds": np.column_stack((center-half_width, center+half_width)),
            "electric": fields[:3], "magnetic": fields[3:], "time": 0.0}
    sphere = extraction.extract_sphere(data, radius=radius, n_theta=16, n_phi=32)
    for c, name in enumerate(NAMES):
        key = "electric" if c < 3 else "magnetic"
        exact = known_component(*sphere["points"].T, c)
        result = sphere[key][:, c % 3]
        np.testing.assert_allclose(result, exact, rtol=0, atol=1e-13)
        rows[name]["sphere_max_absolute_error"] = float(np.max(np.abs(result-exact)))

    # Smooth nonlinear data exercise accuracy under refinement at the SAME sphere.
    sizes = (8, 16, 32, 64)
    errors = []
    for n in sizes:
        grid_nodes = tuple(center[d] + np.linspace(-half_width, half_width, n+1) for d in range(3))
        fields = []
        for c, axes in enumerate(native_axes(grid_nodes)):
            x, y, z = np.meshgrid(*axes, indexing="ij")
            fields.append((c+1)*(x*x + 2*y*y + 3*z*z))
        data.update(nodes=grid_nodes, centers=tuple((a[:-1]+a[1:])/2 for a in grid_nodes),
                    electric=fields[:3], magnetic=fields[3:])
        sampled = extraction.extract_sphere(data, radius=radius, n_theta=16, n_phi=32)
        np.testing.assert_array_equal(sampled["points"], sphere["points"])
        x, y, z = sampled["points"].T
        component_errors = []
        for c in range(6):
            exact = (c+1)*(x*x + 2*y*y + 3*z*z)
            key = "electric" if c < 3 else "magnetic"
            difference = sampled[key][:, c % 3] - exact
            component_errors.append(float(np.sqrt(np.mean(difference*difference))))
        errors.append(component_errors)
    errors = np.asarray(errors)
    orders = np.log2(errors[:-1]/errors[1:])
    assert np.all(errors[1:] < errors[:-1])
    return {"description": "Manufactured interpolation data; no Maxwell solve or PDE-accuracy claim",
            "target": TARGET.tolist(), "h_for_stencils": 1, "components": rows,
            "constant_and_multiaffine_probe_count": len(probes),
            "sphere_point_count": len(sphere["points"]),
            "quadratic_refinement": {"field": "F_c=(c+1)*(x^2+2*y^2+3*z^2)",
                                      "component_order": list(NAMES), "cells_per_axis": sizes,
                                      "spacing": [2*half_width/n for n in sizes],
                                      "sphere_sample_rms_absolute_error": errors.tolist(),
                                      "observed_orders": orders.tolist()}}


def physical_grid(ax, y_range, z_range):
    """Physical Yee cells: one interval in x, one or two in y and z."""
    for y in range(y_range[0], y_range[1]+1):
        for z in range(z_range[0], z_range[1]+1):
            line3(ax, [[0, y, z], [1, y, z]], color="0.75", lw=0.8, zorder=1)
    for x in (0, 1):
        for z in range(z_range[0], z_range[1]+1):
            line3(ax, [[x, y_range[0], z], [x, y_range[1], z]], color="0.75", lw=0.8, zorder=1)
        for y in range(y_range[0], y_range[1]+1):
            line3(ax, [[x, y, z_range[0]], [x, y, z_range[1]]], color="0.75", lw=0.8, zorder=1)
    # Keep the original cell containing TARGET visually prominent.
    for x in (0, 1):
        line3(ax, [[x, 0, 0], [x, 1, 0], [x, 1, 1], [x, 0, 1], [x, 0, 0]],
              color="0.3", lw=1.5, zorder=2)
    for y in (0, 1):
        for z in (0, 1):
            line3(ax, [[0, y, z], [1, y, z]], color="0.3", lw=1.5, zorder=2)


def show_target(ax, label=True):
    xy = project(TARGET)
    ax.scatter(*xy, marker="*", s=155, color="black", zorder=8)
    if label:
        ax.annotate(r"球面点 $\mathbf{y}$", xy, xy+[0.12, 0.28], fontsize=13,
                    arrowprops={"arrowstyle": "-", "lw": .8})


def draw_hx(result):
    plt.rcParams.update({"font.family": ["Heiti TC", "DejaVu Sans"],
                         "font.size": 13, "mathtext.fontset": "stix",
                         "axes.unicode_minus": False, "svg.fonttype": "path"})
    fig = plt.figure(figsize=(12, 8.8), facecolor="white")
    fig.text(.5, .965, r"$H_x$ 在面中心：当前格子的 2 个点 + 邻格的 6 个点", ha="center", fontsize=21)
    fig.text(.5, .920, r"仍取 $h=1$、同一个球面点 $\mathbf{y}=(0.8,\,0.3,\,0.4)$", ha="center", fontsize=14)
    left = fig.add_axes([.035, .405, .36, .455])
    right = fig.add_axes([.49, .365, .47, .50])
    physical_grid(left, (0, 1), (0, 1))
    physical_grid(right, (-1, 1), (-1, 1))
    hx = result["components"]["Hx"]
    for sample in hx["samples"]:
        p = sample["position"]
        original = p[1] == .5 and p[2] == .5
        xy = project(p)
        if original:
            left.scatter(*xy, s=90, color="black", zorder=6)
        right.scatter(*xy, s=85, facecolors="black" if original else "white",
                      edgecolors="black", linewidths=1.4, zorder=6)
    line3(left, [[0, .5, .5], [1, .5, .5]], color="0.5", ls="--", lw=1)
    for x in (0, 1):
        line3(right, [[x, -.5, -.5], [x, .5, -.5], [x, .5, .5],
                     [x, -.5, .5], [x, -.5, -.5]], color="0.35", ls="--", lw=1, zorder=3)
    for y in (-.5, .5):
        for z in (-.5, .5):
            line3(right, [[0, y, z], [1, y, z]], color="0.35", ls="--", lw=1, zorder=3)
    show_target(left)
    show_target(right)
    for ax in (left, right):
        ax.axis("off")
        ax.set_aspect("equal")
    left.set(xlim=(-.28, 1.78), ylim=(-.24, 1.6))
    right.set(xlim=(-.60, 1.78), ylim=(-1.48, 1.6))
    left.set_title(r"① 单个 Yee 格子：两个面中心", fontsize=16, pad=8)
    right.set_title(r"② 代码所取的 8 个 $H_x$", fontsize=16, pad=8)
    left.annotate(r"$(0,\frac{1}{2},\frac{1}{2})$", project([0, .5, .5]), (-.22, .96),
                  fontsize=14, arrowprops={"arrowstyle": "-", "lw": .8})
    left.annotate(r"$(1,\frac{1}{2},\frac{1}{2})$", project([1, .5, .5]), (1.05, .10),
                  fontsize=14, arrowprops={"arrowstyle": "-", "lw": .8})
    left.text(.65, -.19, r"两个点的 $y,z$ 坐标相同", ha="center", fontsize=13)
    right.text(.50, -1.45, r"黑点：本格子 2 个；空心点：邻格 6 个", ha="center", fontsize=13)

    fig.text(.5, .295, r"$H_x$ 的两组坐标：$x\in\{0,1\}$，$y\in\{-0.5,0.5\}$，$z\in\{-0.5,0.5\}$",
             ha="center", fontsize=16)
    fig.text(.5, .235, r"$H_x:\quad (u_H,v_H,w_H)=(0.8,\,0.8,\,0.9)$", ha="center", fontsize=17)
    fig.text(.5, .180, r"$E_x:\quad (u_E,v_E,w_E)=(0.3,\,0.3,\,0.4)$", ha="center", fontsize=17)
    fig.text(.5, .115, r"同一个目标点、同一个权重公式；采样位置不同，所以代入的 $u,v,w$ 不同。",
             ha="center", fontsize=14)
    fig.text(.5, .055, r"field_extraction.py：$E_x$ 用 $(x_c,y,z)$；$H_x$ 用 $(x,y_c,z_c)$。",
             ha="center", fontsize=14)
    return fig


def main():
    results = check_six_components()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "eh_checks.json").write_text(json.dumps(results, indent=2)+"\n")
    fig = draw_hx(results)
    for extension in ("png", "svg"):
        path = OUTPUT / f"yee_hx_interpolation.{extension}"
        fig.savefig(path, dpi=180, facecolor="white", bbox_inches="tight", pad_inches=.12)
        print(path)
    plt.close(fig)
    print("Known-data checks (six components):")
    for name, row in results["components"].items():
        print(f"{name}: max={row['known_data_max_absolute_error']:.3g}, "
              f"sphere max={row['sphere_max_absolute_error']:.3g}, fractions={row['fractions']}")
    print("Quadratic sphere RMS errors:")
    print(np.asarray(results["quadratic_refinement"]["sphere_sample_rms_absolute_error"]))
    print("Observed orders:")
    print(np.asarray(results["quadratic_refinement"]["observed_orders"]))


if __name__ == "__main__":
    main()
