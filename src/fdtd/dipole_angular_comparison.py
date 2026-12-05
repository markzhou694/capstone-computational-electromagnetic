"""Compare surface quadratures on one fixed Yee grid using saved dipole fields."""
import csv
from pathlib import Path

import numpy as np

import dipole_observer_sweep as sweep
import fdtd_dipole_check as dipole
from figure_style import COLORS, save_figure, scientific_plot


def _angular_archives(paths):
    """Check the shared setup before opening the large electric/magnetic arrays."""
    if len(paths) < 2:
        raise ValueError("Provide at least two different angular samplings at the same Yee grid size.")
    dipole.validate_surface_boundaries(paths)
    shared_keys = ("grid_n", "h", "dt", "times", "center", "radius", "epsilon", "mu",
                   "moment", "pulse_duration", "pml_length")
    optional_keys = ("cfl", "steps", "half_width", "pml_cells", "pml_order", "pml_reflection")
    archives = {}
    reference = None
    for path in paths:
        with np.load(path, allow_pickle=False) as data:
            setup = {key: data[key] for key in shared_keys}
            setup.update({key: data[key] for key in optional_keys if key in data})
            if reference is None:
                reference = setup
            else:
                for key in set(reference) | set(setup):
                    if (key not in reference or key not in setup or
                            setup[key].shape != reference[key].shape or
                            not np.allclose(setup[key], reference[key], rtol=1e-12, atol=1e-14)):
                        raise ValueError(f"Different {key} in angular comparison: {path}")
            n_theta, n_phi = int(data["n_theta"]), int(data["n_phi"])
            sampling = (n_theta, n_phi)
            if sampling in archives:
                raise ValueError(f"Repeated angular sampling {sampling} at the same Yee grid size.")
            count = n_theta * n_phi
            points, normals, weights = data["points"], data["normals"], data["weights"]
            if (n_theta < 2 or n_phi < 4 or points.shape != (count, 3) or
                    normals.shape != points.shape or weights.shape != (count,) or
                    not np.allclose(np.linalg.norm(normals, axis=1), 1) or
                    not np.allclose(points, setup["center"] + setup["radius"] * normals) or
                    np.any(weights < 0) or not np.isclose(weights.sum(), 4*np.pi*setup["radius"]**2)):
                raise ValueError(f"Invalid sphere geometry or area weights in {path}")
            archives[sampling] = path
    return [archives[sampling] for sampling in sorted(archives, key=lambda pair: (pair[0]*pair[1], pair))]


def sphere_exact_metrics(surface):
    """Compare saved Yee fields with the ideal dipole on the same sphere and times."""
    from sphere_error_analysis import surface_norms

    times = surface["times"]
    if len(times) < 2 or not np.all(np.diff(times) > 0):
        raise ValueError("The sphere record must contain increasing observation times.")
    points, normals, weights = (surface[k] for k in ("points", "normals", "weights"))
    params = dict(epsilon=float(surface["epsilon"]), mu=float(surface["mu"]),
                  center=surface["center"], p0=surface["moment"], duration=float(surface["pulse_duration"]))
    # Columns are E, H, E_t, H_t. Each row uses the saved positive patch areas.
    differences = np.empty((len(times), 4))
    references = np.empty_like(differences)
    measured = np.empty((len(times), 2))
    for n, t in enumerate(times):
        exact = dipole.dipole_fields(points, [t], **params)
        for i, key in enumerate(("electric", "magnetic")):
            field = surface[key][n]
            measured[n, i] = np.sqrt(np.sum(weights[:, None] * field**2))
            for tangential in (False, True):
                col = i + 2 * tangential
                differences[n, col], references[n, col] = surface_norms(
                    field, exact[i][0], normals, weights, tangential)

    # Relative L2(I x Gamma) = sqrt(trapz_t(sum_q w_q |F_h-F_exact|^2)
    #                               / trapz_t(sum_q w_q |F_exact|^2)).
    # Subtract the vectors before taking their Euclidean norm. For the tangential
    # columns use n x F, whose magnitude equals the tangential projection's.
    dt = np.diff(times)[:, None]
    error_sq = np.sum(0.5 * dt * (differences[:-1]**2 + differences[1:]**2), axis=0)
    exact_sq = np.sum(0.5 * dt * (references[:-1]**2 + references[1:]**2), axis=0)
    relative = np.sqrt(np.divide(error_sq, exact_sq, out=np.full(4, np.nan), where=exact_sq > 0))
    return dict(grid_n=int(surface["grid_n"]), n_theta=int(surface["n_theta"]),
                n_phi=int(surface["n_phi"]), radius=float(surface["radius"]), times=times,
                measured=measured, reference=references[:, :2], relative=relative)


@scientific_plot
def compare_exact_sphere(paths, output_dir):
    """Write sphere waveforms and relative space-time errors for one fixed Yee grid."""
    import matplotlib.pyplot as plt

    rows = [sphere_exact_metrics(dipole.load_surface(path)) for path in _angular_archives(paths)]
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = f"sphere_exact_N{rows[0]['grid_n']}"
    with (output_dir / (stem + ".csv")).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("N", "n_theta", "n_phi", "relative_l2_E", "relative_l2_H",
                         "relative_l2_Et", "relative_l2_Ht"))
        for row in rows:
            writer.writerow((row["grid_n"], row["n_theta"], row["n_phi"], *row["relative"]))

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7), layout="constrained")
    labels = [f"{r['n_theta']}×{r['n_phi']}" for r in rows]
    ticks = np.arange(len(rows))
    for i, field in enumerate(("E", "H")):
        top, bottom = axes[:, i]
        for j, row in enumerate(rows):
            top.plot(row["times"], row["measured"][:, i], color=COLORS[j % len(COLORS)],
                     label=labels[j])
        finest = rows[-1]
        top.plot(finest["times"], finest["reference"][:, i], color="black", ls="--", lw=1.2,
                 label="Analytical dipole")
        top.set(title=rf"$\mathbf{{{field}}}$", xlabel="Time (solver units)",
                ylabel=rf"$\|\mathbf{{{field}}}\|_{{L^2(\Gamma)}}$")
        for col, label, style, color, offset in (
                (i, "Full field", "o-", COLORS[0], 12),
                (i+2, "Tangential field", "s--", COLORS[1], -16)):
            values = np.array([100*r["relative"][col] for r in rows])
            bottom.plot(ticks, values, style, color=color,
                        markerfacecolor="white", label=label)
            for tick, value in zip(ticks, values):
                bottom.annotate(f"{value:.6f}%", (tick, value), xytext=(0, offset),
                                textcoords="offset points", ha="center", fontsize=9, color=color)
        bottom.set(xticks=ticks, xticklabels=labels, xlabel=r"Sphere sampling $N_\theta\times N_\phi$",
                   ylabel=r"Relative $L^2(I\times\Gamma)$ error (%)",
                   title=f"{field} error (zoomed scale)")
        # Zoom the actual percentages, without subtracting a baseline or shifting data.
        bottom.margins(x=.2, y=.5)
        bottom.ticklabel_format(axis="y", style="plain", useOffset=False)
        bottom.legend(loc="upper center", ncol=2, fontsize=8)
        top.set_ylim(bottom=0)
        for ax in (top, bottom):
            ax.grid(axis="y")
    axes[0, 0].legend(fontsize=8)
    fig.text(.5, -.025,
             f"Analytical norm shown with {labels[-1]} surface quadrature; "
             "each error uses its own sampling. Lower axes are zoomed.",
             ha="center", fontsize=9)
    fig.suptitle(rf"Dipole fields on the sampling sphere   $N={finest['grid_n']}$   $R={finest['radius']:g}$")
    save_figure(fig, output_dir / stem, show_material=False)
    plt.close(fig)
    print(f"Saved exact sphere comparison to {output_dir / stem}.pdf", flush=True)
    return rows


@scientific_plot
def _plot_errors(results, output_dir):
    """Two rows for E/H, one column per distance, and one curve per direction."""
    import matplotlib.pyplot as plt

    first = results[0]
    distances = first["distances"]
    errors = 100 * np.stack([r["relative_time_l2"] for r in results])
    ticks = np.arange(len(results))
    sizes = [rf"${int(r['n_theta'])}\times{int(r['n_phi'])}$" for r in results]
    fig, axes = plt.subplots(2, len(distances), squeeze=False, sharex=True,
                             figsize=(max(6.8, 3.3*len(distances)), 6.7), layout="constrained")
    for row, field in enumerate(("E", "H")):
        for column, distance in enumerate(distances):
            ax = axes[row, column]
            for j, unit in enumerate(first["directions"]):
                label = "(" + ", ".join(f"{v:.3f}" for v in unit) + ")"
                ax.plot(ticks, errors[:, column, j, row], label=label,
                        color=COLORS[j % len(COLORS)], marker=("o", "s", "^")[j % 3],
                        linestyle=("-", "--", ":")[j % 3], markerfacecolor="none")
            ax.set_xticks(ticks, sizes)
            ax.set_ylim(bottom=0)
            ax.grid(axis="y")
            if row == 0:
                ax.set_title(rf"$d={distance:g}$")
            if column == 0:
                ax.set_ylabel(rf"$\mathbf{{{field}}}$ relative time-$L^2$ error (%)")
    axes[-1, len(distances)//2].set_xlabel(r"Sphere sampling $N_\theta\times N_\phi$")
    fig.suptitle(rf"Dipole reconstruction at fixed Yee grid $N={int(first['grid_n'])}$")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=min(3, len(labels)),
               title="Unit observation direction")
    save_figure(fig, output_dir / "angular_errors", show_material=False)
    plt.close(fig)


def redraw_angular_comparison(archive_dir, output_dir=None, *, surface_files=None,
                              distances=None, directions=None):
    """Plot saved angular observer errors at one Yee grid and export them as fractions.

    When supplied, surface_files identifies the exact set of angular samplings.
    Check each cached observer record against its source geometry and recording times.
    """
    archive_dir = Path(archive_dir)
    paths = sorted(archive_dir.glob("angular_observers_N*_theta*_phi*.npz"))
    shared = ("grid_n", "h", "dt", "epsilon", "mu", "radius", "center", "moment", "pulse_duration")
    if surface_files is not None:
        sources = _angular_archives(list(surface_files))
        paths = []
        for source in sources:
            with np.load(source, allow_pickle=False) as data:
                n, m, k = (int(data[x]) for x in ("grid_n", "n_theta", "n_phi"))
                path = archive_dir / f"angular_observers_N{n}_theta{m}_phi{k}.npz"
                if not path.is_file():
                    raise FileNotFoundError(f"Missing angular observer archive: {path}")
                if path.stat().st_mtime_ns < Path(source).stat().st_mtime_ns:
                    raise ValueError(f"Angular observer archive predates the surface: {path}")
                with np.load(path, allow_pickle=False) as obs:
                    for key in (*shared, "n_theta", "n_phi"):
                        if not np.array_equal(obs[key], data[key]):
                            raise ValueError(f"Different {key} in surface and observer archive: {path}")
                    delay = (obs["distances"] - data["radius"])*np.sqrt(data["epsilon"]*data["mu"])
                    expected = data["times"][None, :] + delay[:, None]
                    if obs["times"].shape != expected.shape or not np.allclose(
                            obs["times"], expected, rtol=1e-12, atol=1e-14):
                        raise ValueError(f"Different observation window in {path}")
                dipole.validate_surface_boundaries([source, path])
                paths.append(path)
    if len(paths) < 2:
        raise FileNotFoundError(f"Need at least two angular observer archives in {archive_dir}.")
    dipole.validate_surface_boundaries(paths)
    results = []
    samplings = set()
    for path in paths:
        with np.load(path, allow_pickle=False) as data:
            keys = (*shared, "times", "distances", "directions", "n_theta", "n_phi", "relative_time_l2")
            result = {key: data[key] for key in keys}
        pair = (int(result["n_theta"]), int(result["n_phi"]))
        if pair in samplings:
            raise ValueError(f"Repeated sphere sampling {pair} in {archive_dir}")
        samplings.add(pair)
        if results:
            for key in (*shared, "times", "distances", "directions"):
                if not np.array_equal(result[key], results[0][key]):
                    raise ValueError(f"Different {key} in {path}")
        if result["relative_time_l2"].shape != (len(result["distances"]), len(result["directions"]), 2):
            raise ValueError(f"Incomplete observer error array in {path}")
        results.append(result)
    results.sort(key=lambda r: (int(r["n_theta"])*int(r["n_phi"]), int(r["n_theta"])))
    for key, expected in (("distances", distances), ("directions", directions)):
        if expected is not None and not np.array_equal(results[0][key], expected):
            raise ValueError(f"Different observer {key} in {archive_dir}")
    _save_outputs(results, Path(output_dir) if output_dir is not None else archive_dir)
    return results


def compare_angular_surfaces(paths, output_dir, distances=None, directions=None):
    """Replay one Yee grid at different sphere samplings, ordered by sample count.

    The returned observer dictionaries contain E/H histories with shape
    (distances, directions, times, 3), exact references, and relative time-L2
    errors as fractions. Only one sphere's full field histories are loaded at once.
    """
    paths = _angular_archives(list(paths))
    distances = dipole.OBSERVER_DISTANCES if distances is None else distances
    directions = sweep.configured_directions() if directions is None else directions
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for path in paths:
        surface = dipole.load_surface(path)
        print(f"Comparing angular sampling {int(surface['n_theta'])} x {int(surface['n_phi'])}: {path}",
              flush=True)
        result = sweep.evaluate_observers(surface, distances, directions)
        del surface
        results.append(result)
        name = (f"angular_observers_N{int(result['grid_n'])}_theta{int(result['n_theta'])}"
                f"_phi{int(result['n_phi'])}.npz")
        np.savez_compressed(output_dir / name, **result)

    _save_outputs(results, output_dir)
    return results


def _save_outputs(results, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "angular_errors.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("N", "n_theta", "n_phi", "distance", "direction", "ux", "uy", "uz",
                         "relative_l2_E", "relative_l2_H"))
        for result in results:
            for i, distance in enumerate(result["distances"]):
                for j, unit in enumerate(result["directions"]):
                    writer.writerow((result["grid_n"], result["n_theta"], result["n_phi"], distance,
                                     j+1, *unit, *result["relative_time_l2"][i, j]))
    _plot_errors(results, output_dir)
