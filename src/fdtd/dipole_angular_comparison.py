"""Compare surface quadratures on one fixed Yee grid using saved dipole fields."""
import csv
from pathlib import Path

import numpy as np

import dipole_observer_sweep as sweep
import fdtd_dipole_check as dipole
from figure_style import COLORS, boundary_label, save_figure, scientific_plot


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
    fig.suptitle(rf"Dipole reconstruction at fixed Yee grid $N={int(first['grid_n'])}$"
                 + f" ({boundary_label(first)})")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=min(3, len(labels)),
               title="Unit observation direction")
    save_figure(fig, output_dir / "angular_errors", show_material=False)
    plt.close(fig)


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
    return results
