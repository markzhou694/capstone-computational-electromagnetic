"""Click Run to rebuild the Chapter 6 figures from the selected saved dipole grids."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator, NullFormatter, StrMethodFormatter
import numpy as np

import dipole_angular_comparison as angular
import dipole_observer_sweep as sweep
from figure_style import COLORS, save_figure, scientific_plot, sphere_sampling_label
import plot_dipole_observer_sweep as plots

DISTANCES = (0.5, 5.0, 100.0)
DIRECTION = 1  # One-based, as in the observer error tables.
CHAPTER_DIR = Path(__file__).resolve().parents[1] / "outputs/presentation/chapter6"


@scientific_plot
def sphere_convergence(results, errors, output):
    """Markers are measured relative vector L2 errors in time and surface area."""
    h = np.array([r["h"] for r in results], dtype=float)
    counts = [int(r["grid_n"]) for r in results]
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.4), sharey=True, layout="constrained")
    for i, (field, ax) in enumerate(zip(("E", "H"), axes)):
        for col, label, marker, color in ((i, field, "o", COLORS[0]),
                                          (i+2, field+"_t", "s", COLORS[1])):
            values = 100 * errors[:, col]
            order = sweep.dipole.estimate_order(h, values)
            # Least squares in log space: log C = mean(log(error) - p log(h)).
            scale = np.exp(np.mean(np.log(values) - order*np.log(h)))
            ax.loglog(counts, scale*h**order, color=color, lw=1.5)
            ax.plot(counts, values, marker, color=color, mfc="white",
                    label=rf"${label}$ fit  $p={order:.2f}$")
            print(f"Sphere {label}: p={order:.5f}; measured errors (%)={values}")
        # Offset the slope guide for visibility; its vertical scale is arbitrary.
        guide = 1.35 * 100*errors[0, i] * (h/h[0])**2
        ax.loglog(counts, guide, "k--", lw=1.3, label=r"Theoretical slope  $p=2$")
        ax.set(title=rf"$\mathbf{{{field}}}$", xlabel="Cells per axis  $N$", xticks=counts)
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.grid(axis="y")
        ax.legend(fontsize=9)
    axes[0].set_ylabel(r"Relative $L^2(I\times\Gamma)$ error (%)")
    fig.suptitle("Convergence of dipole fields on the sampling sphere\n"
                 + sphere_sampling_label(results[0], show_total=False))
    save_figure(fig, output/"sphere_convergence", show_material=False)
    plt.close(fig)


def generate(grids=None, study=None, output=CHAPTER_DIR, *, pml_type=None):
    output = Path(output)
    grids = sweep.SELECTED_N if grids is None else grids
    paths = sweep.saved_surface_files(study, grids)
    if len(paths) < 2:
        raise ValueError("Select at least two saved grids to estimate convergence orders.")
    method = sweep.dipole.validate_surface_boundaries(paths)[0]
    if pml_type is not None and pml_type != method:
        raise ValueError(f"Selected {pml_type}, but the saved surfaces use {method}.")
    directions = sweep.unit_directions(sweep.configured_directions())
    distances = np.asarray(sweep.dipole.OBSERVER_DISTANCES)
    indices = [list(distances).index(d) for d in DISTANCES]
    direction = DIRECTION - 1
    if not 0 <= direction < len(directions):
        raise ValueError("Select a direction from the recorded observer list.")
    results, errors = [], []
    for path in paths:
        surface = sweep.dipole.load_surface(path)
        if results:
            for k in ("radius","center","moment","pulse_duration","epsilon","mu","n_theta","n_phi"):
                np.testing.assert_array_equal(surface[k], results[0][k], err_msg=f"Different {k}: {path}")
        cache = plots.study_output_dir(method) / f"observers_N{int(surface['grid_n'])}.npz"
        observer = plots._cached_observer(cache, path, distances, directions)
        if observer is None:
            observer = sweep.evaluate_observers(surface, distances, directions)
        results.append(observer)
        errors.append(angular.sphere_exact_metrics(surface)["relative"])
        del surface
    sphere_convergence(results, np.asarray(errors), output)
    plots.plot_convergence(results, output, indices, "convergence_near_far", show_orders=True)
    plots.plot_pulse_errors(results, output, distance_indices=indices[1:],
                           direction_indices=[direction], show_orders=True, save_normalization=False)
    print(f"Saved Chapter 6 figures to {output}")


if __name__ == "__main__":
    generate()
