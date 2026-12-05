"""Plot saved observer-distance results; no FDTD or reconstruction is run.

Run this file directly in the sci environment to export PNG/PDF figures.
Use --input-dir to select another saved observer sweep. Plot titles,
labels, colors, and layout are set in plot_results().
"""

import argparse
from pathlib import Path
import numpy as np
from figure_style import COLORS, SCIENTIFIC_STYLE, save_figure, sphere_sampling_label, boundary_label


def study_output_dir(method="cpml"):
    """Directory for this dipole distance study using the specified absorber."""
    return Path(__file__).resolve().parents[1] / "outputs/fdtd_dipole" / f"dipole_distance_sweep_{method}"


DATA_DIR = study_output_dir()
DRAW_PULSE_ERRORS = True
PULSE_DIRECTIONS = (0,)  # Zero-based indices: (0,) fixes direction (1,1,1); None draws all directions.
TAIL_DELAY = 0.05        # Tail panels begin this long after the exact pulse ends.


def plot_convergence(results, output_dir, distance_indices=None, stem="convergence"):
    """Plot E/H error versus N; optionally select distances for a compact report figure."""
    import matplotlib.pyplot as plt

    results = sorted(results, key=lambda result: float(result["h"]), reverse=True)
    first = results[0]
    distances = first["distances"]
    selected = list(range(len(distances))) if distance_indices is None else list(distance_indices)
    counts = [int(result["grid_n"]) for result in results]
    labels = ["(" + ", ".join(f"{x:.3f}" for x in direction) + ")"
              for direction in first["directions"]]
    subtitle = (rf"$\varepsilon={float(first['epsilon']):g},\ \mu={float(first['mu']):g}$ on $\mathbb{{R}}^3$"
                + "    " + sphere_sampling_label(first, show_total=False)
                + "    " + boundary_label(first))
    with plt.rc_context(SCIENTIFIC_STYLE):
        fig, axes = plt.subplots(2, len(selected), squeeze=False,
                                 figsize=(max(8.5, 3.6*len(selected)), 5.4 if len(selected) <= 2 else 7.5), layout="constrained")
        for column, i in enumerate(selected):
            distance = distances[i]
            for field, name in enumerate(("E", "H")):
                ax = axes[field, column]
                for j, label in enumerate(labels):
                    errors = [100*result["relative_time_l2"][i, j, field] for result in results]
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
        fig.legend(axes[0, 0].lines, labels, loc="outside lower center",
                   ncol=min(3, len(labels)), title="Unit observation direction", fontsize=10)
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
                + "    " + sphere_sampling_label(first, show_total=False)
                + "    " + boundary_label(first))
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


def plot_pulse_errors(results, output_dir):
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
    selected = range(len(finest["directions"])) if PULSE_DIRECTIONS is None else PULSE_DIRECTIONS
    normalization = []
    with plt.rc_context(SCIENTIFIC_STYLE):
        for j in selected:
            if not 0 <= j < len(finest["directions"]):
                raise ValueError("PULSE_DIRECTIONS contains an invalid direction index.")
            for i, distance in enumerate(finest["distances"]):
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
                details += (rf"    $\varepsilon={float(finest['epsilon']):g},\ "
                            rf"\mu={float(finest['mu']):g}$ on $\mathbb{{R}}^3$")
                fig.suptitle("Reconstruction error during and after the pulse\n" + details
                             + "\n" + sphere_sampling_label(finest, show_total=False)
                             + "    " + boundary_label(finest), fontsize=13)
                tag = f"{distance:.8g}".replace(".", "p")
                save_figure(fig, output_dir / f"direction{j+1:02d}_d{tag}.pdf", show_material=False)
                plt.close(fig)
    np.savetxt(output_dir / "normalization.csv", normalization, delimiter=",", comments="",
               header="distance,direction,peak_exact_E,peak_exact_H")


def load_results(directory, *, include_histories=False, pml_type=None):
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
    results = []
    for path in paths:
        with np.load(path, allow_pickle=False) as data:
            method = str(data['pml_type'].item()) if 'pml_type' in data else 'pml'
            if pml_type is not None and method != pml_type:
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--pml-type", choices=("pml", "cpml", "pec"),
                        help="plot only records saved with this boundary method; does not relabel data")
    args = parser.parse_args()
    input_dir = args.input_dir or (study_output_dir(args.pml_type) if args.pml_type else DATA_DIR)
    output_dir = input_dir if args.output_dir is None else args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_results(load_results(input_dir, include_histories=DRAW_PULSE_ERRORS,
                             pml_type=args.pml_type), output_dir)
    print(f"Saved observer comparison figures to {output_dir}")


if __name__ == "__main__":
    main()
