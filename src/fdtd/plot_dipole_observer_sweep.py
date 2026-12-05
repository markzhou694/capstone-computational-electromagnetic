"""Generate the dipole figures from the archived run, without an FDTD solve.

Run directly to compare Yee refinement, observer distance, pulse residuals,
and sphere sampling. Reuse observer waveforms, reconstructing from saved
sphere histories when needed. --input-dir can also select a legacy observer sweep.
"""

import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile
import numpy as np
from figure_style import COLORS, SCIENTIFIC_STYLE, save_figure, sphere_sampling_label, boundary_label


def study_output_dir(method="cpml"):
    """Directory for this dipole distance study using the specified absorber."""
    return Path(__file__).resolve().parents[1] / "outputs/fdtd_dipole" / f"dipole_distance_sweep_{method}"


DATA_DIR = None  # None uses the recording script's output. Set a Path to select an older study.
SELECTED_N = None  # All saved Yee grids. Examples: (128, 208, 272) or 272.
DRAW_PULSE_ERRORS = True
PULSE_DIRECTIONS = (0,)  # Zero-based indices: (0,) fixes direction (1,1,1); None draws all directions.
TAIL_DELAY = 0.05        # Tail panels begin this long after the exact pulse ends.


def medium_label(result):
    epsilon, mu = float(result["epsilon"]), float(result["mu"])
    if epsilon == mu:
        return rf"$\varepsilon=\mu={epsilon:g}$ on $\mathbb{{R}}^3$"
    return rf"$\varepsilon={epsilon:g},\ \mu={mu:g}$ on $\mathbb{{R}}^3$"


def plot_refinement(results, output_dir, *, tail_delay=TAIL_DELAY):
    """Plot saved refinement results with separate scales for the pulse and the residual tail."""
    import matplotlib.pyplot as plt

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
            tail = time >= pulse_end + tail_delay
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
            tail_ax.set(xlabel="Time after pulse", ylim=(0, None), xlim=(tail_delay, None))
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


def plot_direction_errors(results_by_point, directions, output_dir, *, random_seed=None):
    """Plot errors against N, label unit directions, and save fitted orders."""
    import matplotlib.pyplot as plt

    from fdtd_dipole_check import estimate_order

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


def plot_convergence(results, output_dir, distance_indices=None, stem="convergence", show_orders=False):
    """Plot E/H error versus N; optionally select distances for a compact report figure."""
    import matplotlib.pyplot as plt
    from fdtd_dipole_check import estimate_order

    results = sorted(results, key=lambda result: float(result["h"]), reverse=True)
    first = results[0]
    distances = first["distances"]
    selected = list(range(len(distances))) if distance_indices is None else list(distance_indices)
    counts = [int(result["grid_n"]) for result in results]
    labels = ["(" + ", ".join(f"{x:.3f}" for x in direction) + ")"
              for direction in first["directions"]]
    subtitle = (rf"$\varepsilon={float(first['epsilon']):g},\ \mu={float(first['mu']):g}$ on $\mathbb{{R}}^3$"
                + "    " + sphere_sampling_label(first, show_total=False))
    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, len(selected), squeeze=False,
                                 figsize=(max(8.5, 3.6*len(selected)), 5.4 if len(selected) <= 2 else 7.5), layout="constrained")
        for column, i in enumerate(selected):
            distance = distances[i]
            panel_orders = []
            for field, name in enumerate(("E", "H")):
                ax = axes[field, column]
                fitted = []
                for j, label in enumerate(labels):
                    errors = [100*result["relative_time_l2"][i, j, field] for result in results]
                    if show_orders:
                        fitted.append(estimate_order([r["h"] for r in results], errors))
                    ax.plot(counts, errors, color=COLORS[j % len(COLORS)],
                            marker=("o", "s", "^")[j % 3],
                            linestyle=("-", "--", ":")[j % 3],
                            markerfacecolor="none", label=label)
                ax.set(title=rf"$\mathbf{{{name}}}$, $d={distance:.3g}$", xlabel=r"$N$",
                       xticks=counts, ylim=(0, None))
                if len(counts) > 5:
                    ax.tick_params(axis="x", labelrotation=45)
                ax.grid(axis="y")
                if column == 0:
                    ax.set_ylabel(r"Relative time-$L^2$ error (%)")
                panel_orders.append(fitted)
            if show_orders:
                entries = [f"{j+1}    {e:.2f}    {h:.2f}" for j, (e, h) in enumerate(zip(*panel_orders))]
                axes[1, column].legend(axes[1, column].lines, entries, title="Direction     p(E)    p(H)",
                                       loc="upper center", bbox_to_anchor=(.5, -.28),
                                       fontsize=9, title_fontsize=9, ncol=2 if len(entries)>6 else 1)
        if not show_orders:
            fig.legend(axes[0, 0].lines, labels, loc="outside lower center",
                       ncol=min(3, len(labels)), title="Unit observation direction", fontsize=10)
        else:
            fig.text(.5, -.02, "Unit directions   " + "     ".join(
                f"{j+1}: {label}" for j, label in enumerate(labels)), ha="center", fontsize=8, wrap=True)
        fig.suptitle("Reconstruction convergence at different distances\n" + subtitle, fontsize=15)
        save_figure(fig, output_dir / f"{stem}.pdf", show_material=False)
        plt.close(fig)



def plot_results(results, output_dir):
    """MATLAB-style boxed axes; N for convergence, distance for the finest grid."""
    import matplotlib.pyplot as plt

    results = sorted(results, key=lambda result: float(result["h"]), reverse=True)
    first, finest = results[0], results[-1]
    distances = first["distances"]
    counts = [int(result["grid_n"]) for result in results]
    labels = ["(" + ", ".join(f"{x:.3f}" for x in direction) + ")"
              for direction in first["directions"]]
    subtitle = (rf"$\varepsilon={float(first['epsilon']):g},\ \mu={float(first['mu']):g}$ on $\mathbb{{R}}^3$"
                + "    " + sphere_sampling_label(first, show_total=False))
    plot_convergence(results, output_dir)
    if len(distances) > 1:
        plot_convergence(results, output_dir, (0, len(distances)-1), "convergence_near_far")
    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(1, 2, figsize=(8.5, 5.6), layout="constrained")
        for field, (ax, name) in enumerate(zip(axes, ("E", "H"))):
            for j, label in enumerate(labels):
                ax.semilogx(distances, 100*finest["relative_time_l2"][:, j, field],
                            color=COLORS[j % len(COLORS)], marker=("o", "s", "^")[j % 3],
                            linestyle=("-", "--", ":")[j % 3], markerfacecolor="none", label=label)
            ax.set(title=rf"$\mathbf{{{name}}}$", xlabel=r"Distance from the source $d$",
                   xticks=distances, xticklabels=[f"{d:.3g}" for d in distances], ylim=(0, None))
            ax.grid(axis="y")
        axes[0].set_ylabel(r"Relative time-$L^2$ error (%)")
        fig.legend(axes[0].lines, labels, loc="outside lower center",
                   ncol=min(3, len(labels)), title="Unit observation direction", fontsize=10)
        fig.suptitle(f"Reconstruction error versus distance, $N={counts[-1]}$\n" + subtitle,
                     fontsize=14)
        save_figure(fig, output_dir / "distance_errors.pdf", show_material=False)
        plt.close(fig)

    if DRAW_PULSE_ERRORS and "electric" in first:
        plot_pulse_errors(results, output_dir / "pulse_errors")


def plot_pulse_errors(results, output_dir, *, distance_indices=None, direction_indices=None,
                      show_orders=False, save_normalization=True):
    """One 2-by-2 pulse/tail figure per distance and selected direction.

    At each observer, every N uses the SAME reference peak, sampled on the
    finest grid's time axis: e_N(t)=100*|F_N(t)-F_exact(t)|/peak_exact.
    Each observer has its own denominator; E and H are normalized separately.
    Upper x=t-d/c, lower x=t-d/c-Ts. Stored field histories are not changed.
    """
    import matplotlib.pyplot as plt

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    results = sorted(results, key=lambda result: float(result["h"]), reverse=True)
    finest = results[-1]
    selected = PULSE_DIRECTIONS if direction_indices is None else direction_indices
    if selected is None:
        selected = range(len(finest["directions"]))
    if distance_indices is None:
        distance_indices = range(len(finest["distances"]))
    normalization = []
    with plt.rc_context(SCIENTIFIC_STYLE):
        for j in selected:
            if not 0 <= j < len(finest["directions"]):
                raise ValueError("PULSE_DIRECTIONS contains an invalid direction index.")
            for i in distance_indices:
                distance = finest["distances"][i]
                peaks = [np.linalg.norm(finest["reference_"+key][i, j], axis=-1).max()
                         for key in ("electric", "magnetic")]
                if min(peaks) <= 0 or not np.isfinite(peaks).all():
                    raise ValueError("Peak normalization requires nonzero finite exact E and H.")
                normalization.append([distance, j+1, *peaks])
                fig, axes = plt.subplots(2, 2, figsize=(9, 5.8), sharex="row", sharey="row",
                                         layout="constrained")
                for k, result in enumerate(results):
                    c = 1/np.sqrt(float(result["epsilon"])*float(result["mu"]))
                    time = result["times"][i] - distance/c
                    duration = float(result["pulse_duration"])
                    pulse = (time >= -.05) & (time <= duration+.05)
                    tail = time >= duration+TAIL_DELAY
                    if not np.any(tail):
                        raise ValueError("The saved observation window does not include the requested tail.")
                    for column, key in enumerate(("electric", "magnetic")):
                        error = 100*np.linalg.norm(result[key][i, j]-result["reference_"+key][i, j],
                                                   axis=-1)/peaks[column]
                        style = dict(color=COLORS[k % len(COLORS)],
                                     linestyle=("-", "--", ":")[k % 3],
                                     label=rf"$N={int(result['grid_n'])}$")
                        axes[0, column].plot(time[pulse], error[pulse], **style)
                        axes[1, column].plot(time[tail]-duration, error[tail], **style)
                for column, field in enumerate(("E", "H")):
                    axes[0, column].axvline(duration, color="gray", lw=.8, label="Exact pulse ends")
                    axes[0, column].set(title=rf"$\mathbf{{{field}}}$", xlabel="Time since arrival",
                                        ylim=(0, None))
                    axes[1, column].set(xlabel="Time after pulse", xlim=(TAIL_DELAY, None),
                                        ylim=(0, None))
                    for ax in axes[:, column]:
                        ax.grid(axis="y")
                axes[0, 0].set_ylabel("Pulse error (%)")
                axes[1, 0].set_ylabel("Residual amplitude (%)")
                handles, labels = axes[0, 0].get_legend_handles_labels()
                fig.legend(handles, labels, loc="outside lower center", ncol=min(4, len(handles)))
                direction = ",".join(f"{x:.3f}" for x in finest["directions"][j])
                details = rf"$d={distance:.6g},\ \widehat{{\mathbf{{u}}}}=({direction})$"
                if show_orders:
                    from fdtd_dipole_check import estimate_order
                    orders = [estimate_order([r["h"] for r in results],
                                             [r["relative_time_l2"][i, j, f] for r in results])
                              for f in (0, 1)]
                    details += rf"    $p_E={orders[0]:.2f},\ p_H={orders[1]:.2f}$"
                details += (rf"    $\varepsilon={float(finest['epsilon']):g},\ "
                            rf"\mu={float(finest['mu']):g}$ on $\mathbb{{R}}^3$")
                fig.suptitle("Reconstruction error during and after the pulse\n" + details
                             + "\n" + sphere_sampling_label(finest, show_total=False), fontsize=13)
                tag = f"{distance:.8g}".replace(".", "p")
                save_figure(fig, output_dir / f"direction{j+1:02d}_d{tag}.pdf", show_material=False)
                plt.close(fig)
    if save_normalization:
        np.savetxt(output_dir / "normalization.csv", normalization, delimiter=",", comments="",
                   header="distance,direction,peak_exact_E,peak_exact_H")


def selected_counts(requested, available):
    """Return unique selected cell counts in increasing order."""
    available = sorted(available)
    if requested is None:
        return available
    if isinstance(requested, (int, np.integer)):
        requested = [requested]
    counts = list(requested)
    if not counts or any(type(n) is bool or not isinstance(n, (int, np.integer)) for n in counts):
        raise ValueError("Select one or more integer Yee grid sizes.")
    if len(set(counts)) != len(counts):
        raise ValueError(f"Repeated Yee grid size in {counts}.")
    missing = sorted(set(counts) - set(available))
    if missing:
        raise ValueError(f"No saved data for N={missing}. Available N: {available}.")
    return sorted(counts)


def load_results(directory, *, include_histories=False, pml_type=None, grids=None):
    """Read plot metadata/errors; include E/H histories only for pulse/tail plots."""
    keys = ("h", "grid_n", "distances", "directions", "epsilon", "mu",
            "n_theta", "n_phi", "relative_time_l2")
    if include_histories:
        keys += ("times", "pulse_duration", "electric", "magnetic",
                 "reference_electric", "reference_magnetic")
    directory = Path(directory)
    table = directory / "errors.csv"
    # A replay can use fewer grids than an earlier run in the same directory.
    # The error table lists the grids and distances of the last completed sweep.
    if table.is_file():
        rows = np.loadtxt(table, delimiter=",", skiprows=1, usecols=(0, 2), ndmin=2)
        counts = np.unique(rows[:, 0]).astype(int)
        paths = [directory / f"observers_N{n}.npz" for n in counts]
        table_distances = np.unique(rows[:, 1])
    else:
        paths = directory.glob("observers_N*.npz")
        table_distances = None
    by_count = {int(path.stem.removeprefix("observers_N")): path for path in paths}
    counts = selected_counts(grids, by_count)
    results = []
    for n in counts:
        path = by_count[n]
        with np.load(path, allow_pickle=False) as data:
            method = str(data['pml_type'].item()) if 'pml_type' in data else 'pml'
            if pml_type is not None and method != pml_type:
                if grids is not None:
                    raise ValueError(f"The saved N={n} archive uses {method}, requested {pml_type}.")
                continue
            result = {key: data[key] for key in keys}
            if table_distances is not None:
                np.testing.assert_allclose(result["distances"], table_distances,
                                           err_msg=f"Observer distances differ from {table}.")
            for key in ('pml_type', 'cpml_kappa_max', 'cpml_alpha_max', 'moment', 'center', 'radius'):
                if key in data:
                    result[key] = data[key]
            # These observer archives predate CPML when no method is recorded.
            result.setdefault('pml_type', np.asarray('pml'))
            results.append(result)
    if not results:
        raise FileNotFoundError(f"No observers_N*.npz files for {pml_type or 'any method'} in {directory}.")
    if len({boundary_label(result) for result in results}) != 1:
        raise ValueError('Select one method with --pml-type; PML and CPML are different refinement studies.')
    shared = ("distances", "directions", "n_theta", "n_phi", "epsilon", "mu",
              "moment", "center", "radius", "pulse_duration")
    if boundary_label(results[0]) == "CPML":
        shared += ("cpml_kappa_max", "cpml_alpha_max")
    for result in results[1:]:
        for key in shared:
            if key in results[0] or key in result:
                if key not in results[0] or key not in result:
                    raise ValueError(f"Missing shared setting {key} in an observer file.")
                np.testing.assert_allclose(result[key], results[0][key],
                                           err_msg=f"Different {key} across observer files.")
    return sorted(results, key=lambda result: float(result["h"]), reverse=True)


def _cached_observer(cache, path, distances, directions):
    """Check that saved observers match the sampled surface and evaluation points."""
    from fdtd_dipole_check import boundary_signature

    if not cache.is_file() or cache.stat().st_mtime_ns < path.stat().st_mtime_ns:
        return None
    with np.load(cache, allow_pickle=False) as obs, np.load(path, allow_pickle=False) as raw:
        keys = ("grid_n", "h", "dt", "n_theta", "n_phi", "epsilon", "mu", "radius",
                "center", "pulse_duration", "moment")
        delay = (distances - float(raw["radius"])) * np.sqrt(raw["epsilon"]*raw["mu"])
        times = raw["times"][None, :] + delay[:, None]
        if (all(np.array_equal(raw[k], obs[k]) for k in keys)
                and np.array_equal(obs["distances"], distances)
                and np.array_equal(obs["directions"], directions)
                and obs["times"].shape == times.shape
                and np.allclose(obs["times"], times, rtol=1e-12, atol=1e-14)
                and boundary_signature(obs) == boundary_signature(raw)):
            return dict(obs)
    return None


def plot_surface_study(study, groups, output_dir, pml_type=None):
    """Compare N at fixed angular sampling, then angular sampling at the largest N."""
    import dipole_angular_comparison as angular
    import dipole_observer_sweep as sweep

    paths = sweep.fixed_sampling_files(groups)
    method = sweep.dipole.validate_surface_boundaries(paths)[0]
    if pml_type is not None and method != pml_type:
        raise ValueError(f"Selected {pml_type}, but the saved study uses {method}.")
    output_dir.mkdir(parents=True, exist_ok=True)
    finest_n = max(groups)
    finest = list(groups[finest_n].values())
    if len(finest) > 1:
        angular.compare_exact_sphere(finest, output_dir)
    directions = sweep.unit_directions(sweep.configured_directions())
    distances = np.asarray(sweep.dipole.OBSERVER_DISTANCES)

    results = []
    for path in paths:
        n = int(path.parent.name[1:])
        cache = output_dir / f"observers_N{n}.npz"
        result = _cached_observer(cache, path, distances, directions)
        if result is None:
            shared_cache = study / "observer_plots" / cache.name
            if shared_cache != cache:
                result = _cached_observer(shared_cache, path, distances, directions)
            if result is None and n == finest_n:
                # The angular sweep records the same observers on this grid.
                saved = study / f"finest_N{n}" / path.name.replace("sphere_", "angular_observers_", 1)
                result = _cached_observer(saved, path, distances, directions)
            if result is None:
                print(f"Reconstructing observers from {path}", flush=True)
                surface = sweep.dipole.load_surface(path)
                result = sweep.evaluate_observers(surface, distances, sweep.configured_directions())
                del surface
            with NamedTemporaryFile(dir=output_dir, suffix=".npz", delete=False) as stream:
                temp = Path(stream.name)
            try:
                np.savez_compressed(temp, **result)
                temp.replace(cache)
            finally:
                temp.unlink(missing_ok=True)
        results.append(result)
    for r in results[1:]:
        for k in ("center", "moment", "epsilon", "mu", "pulse_duration", "radius", "n_theta", "n_phi"):
            if not np.array_equal(r[k], results[0][k]):
                raise ValueError(f"Spatial refinement has inconsistent {k}.")
    sweep.save_tables(results, output_dir)
    plot_results(results, output_dir)

    if len(finest) > 1:
        # Prefer any reconstructed angular observers next to our figures, then
        # the ones saved by fdtd_dipole_check at the end of the production run.
        for folder in (output_dir, study / f"finest_N{finest_n}"):
            if not any(folder.glob("angular_observers_N*.npz")):
                continue
            try:
                angular.redraw_angular_comparison(folder, output_dir, surface_files=finest,
                                                  distances=distances, directions=directions)
            except (FileNotFoundError, ValueError) as exc:
                print(f"Skipping angular cache in {folder}: {exc}")
                continue
            break
        else:
            angular.compare_angular_surfaces(finest, output_dir, distances=distances)


def main():
    from dipole_observer_sweep import nested_surface_groups
    from fdtd_dipole_check import angular_study_dir
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter6", action="store_true", help="rebuild the selected presentation figures")
    parser.add_argument("--input-dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--grids", nargs="+", type=int, default=SELECTED_N, metavar="N",
                        help="Yee cells per axis to plot, e.g. --grids 128 208 272")
    parser.add_argument("--pml-type", choices=("pml", "cpml", "pec"),
                        help="plot only records saved with this boundary method; does not relabel data")
    args = parser.parse_args()
    if args.chapter6:
        import plot_dipole_chapter6 as chapter
        chapter.generate(args.grids, args.input_dir, args.output_dir or chapter.CHAPTER_DIR,
                         pml_type=args.pml_type)
        return
    input_dir = args.input_dir or DATA_DIR
    if input_dir is None:
        input_dir = angular_study_dir(args.pml_type)
        if not nested_surface_groups(input_dir):
            # Accept archives made before the separate recording entry was introduced.
            legacy = (study_output_dir(args.pml_type) if args.pml_type else
                      input_dir.parent / "far_grid_refinement")
            if legacy.is_dir():
                input_dir = legacy
    input_dir = Path(input_dir)
    print(f"Reading dipole results from {input_dir}", flush=True)
    groups = nested_surface_groups(input_dir)
    if groups:
        study = input_dir.parent if input_dir.name == "surfaces" else input_dir
        counts = selected_counts(args.grids, groups)
        groups = {n: groups[n] for n in counts}
        output_dir = args.output_dir or study / "observer_plots"
        if args.grids is not None and args.output_dir is None:
            output_dir /= "N" + "_".join(map(str, counts))
        plot_surface_study(study, groups, output_dir, args.pml_type)
    else:
        results = load_results(input_dir, include_histories=DRAW_PULSE_ERRORS,
                               pml_type=args.pml_type, grids=args.grids)
        output_dir = args.output_dir or input_dir
        if args.grids is not None and args.output_dir is None:
            counts = sorted(int(r["grid_n"]) for r in results)
            output_dir /= "N" + "_".join(map(str, counts))
        output_dir.mkdir(parents=True, exist_ok=True)
        if args.grids is not None:
            from dipole_observer_sweep import save_tables
            save_tables(results, output_dir)
        plot_results(results, output_dir)
    print(f"Saved observer comparison figures to {output_dir}")


if __name__ == "__main__":
    main()
