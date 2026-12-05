"""Evaluate the exact and reconstructed dipole fields at several distances and directions.

Running this file replays one fixed angular sampling across the saved Yee grids.
Pass --study-dir to choose a surface study, --surface-files to select individual
archives, or --distances to select other observers. Distances are measured
from the source center in solver units. Use --plot-only to redraw saved
observer waveforms. Run fdtd_dipole_check.py to record new sphere fields.
"""

import argparse
from pathlib import Path
import re
import numpy as np

import fdtd_dipole_check as dipole
from plot_dipole_observer_sweep import plot_results, load_results, selected_counts, study_output_dir


# Click Run to replay these Yee grids (cells per axis). Use 208 for one grid or None for all.
SELECTED_N = (128, 160, 232, 272 )


def unit_directions(directions):
    """Normalize a finite, nonzero (Nd,3) array of observer directions."""
    directions = np.asarray(directions, dtype=float)
    if directions.ndim != 2 or directions.shape[1] != 3 or len(directions) == 0:
        raise ValueError("Directions must have shape (Nd,3), with Nd > 0.")
    lengths = np.linalg.norm(directions, axis=1)
    if not np.isfinite(directions).all() or np.any(lengths == 0):
        raise ValueError("Every direction must be finite and nonzero.")
    return directions / lengths[:, None]


def observer_distances(distances, radius):
    """Return strictly increasing observer radii outside the extraction sphere."""
    distances = np.asarray(distances, dtype=float)
    if (distances.ndim != 1 or len(distances) == 0
            or not np.isfinite(distances).all() or np.any(distances <= radius)
            or np.any(np.diff(distances) <= 0)):
        raise ValueError("Distances must increase strictly and all exceed the sphere radius.")
    return distances


def evaluate_observers(surface, distances, directions):
    """Return full E/H and exact references, each (Nr,Nd,Nt,3), without solving.

    x_ij = center + distances[i]*directions[j], with unit directions.
    I_i = [(d_i-R)/c, (d_i-R)/c+T_end]; hence t-d_i/c has the same
    range for every distance. check_far_field uses the full finite-distance
    surface integral and full dipole reference, despite its historical name.
    Relative time-L2 denominators are the exact fields at each observer.
    """
    directions = unit_directions(directions)
    distances = observer_distances(distances, float(surface["radius"]))
    nr, nd, nt = len(distances), len(directions), len(surface["times"])
    result = {key: np.empty((nr, nd, nt, 3)) for key in
              ("electric", "magnetic", "reference_electric", "reference_magnetic")}
    result.update(times=np.empty((nr, nt)), points=np.empty((nr, nd, 3)),
                  relative_time_l2=np.empty((nr, nd, 2)),
                  distances=distances, directions=directions)
    for key in ("center", "radius", "epsilon", "mu", "moment", "pulse_duration",
                "grid_n", "h", "dt", "n_theta", "n_phi"):
        result[key] = surface[key]
    for key in ("pml_type", "cpml_kappa_max", "cpml_alpha_max"):
        if key in surface:
            result[key] = surface[key]
    for i, distance in enumerate(distances):
        for j, direction in enumerate(directions):
            point = np.asarray(surface["center"]) + distance*direction
            observer = dipole.check_far_field(surface, point=point)
            result["times"][i] = observer["times"]
            result["points"][i, j] = point
            for key in ("electric", "magnetic", "reference_electric", "reference_magnetic"):
                result[key][i, j] = observer[key]
            errors = [observer["relative_time_l2_E"], observer["relative_time_l2_H"]]
            result["relative_time_l2"][i, j] = errors
            print(f"N={int(surface['grid_n'])}, d={distance:.6g}, direction {j+1}/{nd}: "
                  f"E={errors[0]:.4%}, H={errors[1]:.4%}", flush=True)
    return result


def save_tables(results, output_dir):
    """Save errors as fractions and fit log(error)=log(C)+p*log(h)."""
    first = results[0]
    rows, order_rows = [], []
    h = [float(result["h"]) for result in results]
    moment = np.asarray(first["moment"], dtype=float)
    moment = moment / np.linalg.norm(moment)
    for i, distance in enumerate(first["distances"]):
        for j, direction in enumerate(first["directions"]):
            theta = np.degrees(np.arccos(np.clip(direction @ moment, -1, 1)))
            errors = np.array([result["relative_time_l2"][i, j] for result in results])
            for result, error in zip(results, errors):
                rows.append([result["grid_n"], result["h"], distance, j+1,
                             *direction, theta, *error])
            orders = [dipole.estimate_order(h, errors[:, field]) for field in (0, 1)]
            order_rows.append([distance, j+1, *direction, theta, *orders])
    np.savetxt(output_dir / "errors.csv", rows, delimiter=",", comments="",
               header="N,h,distance,direction,ux,uy,uz,theta_deg,relative_l2_E,relative_l2_H")
    np.savetxt(output_dir / "orders.csv", order_rows, delimiter=",", comments="",
               header="distance,direction,ux,uy,uz,theta_deg,p_E,p_H")


def configured_directions():
    """Return the prescribed and seeded observation directions in study order."""
    return np.vstack(((1, 1, 1), *dipole.EXTRA_DIRECTIONS,
                      dipole.random_directions(dipole.RANDOM_DIRECTION_COUNT,
                                               dipole.RANDOM_DIRECTION_SEED)))


def run_observer_sweep(output_dir=None, *, surface_files=None, distances=None):
    """Record one sphere per Yee grid, or replay supplied files, then evaluate every observer."""
    distances = dipole.OBSERVER_DISTANCES if distances is None else distances
    if surface_files is None:
        distances = observer_distances(distances, dipole.RADIUS)
        grids_or_files = dipole.refinement_grid_counts()
        if output_dir is None:
            output_dir = dipole.refinement_output_dir()
    else:
        grids_or_files = [Path(path) for path in surface_files]
        if not grids_or_files:
            raise ValueError("Provide at least one sphere file for replay.")
        method = dipole.validate_surface_boundaries(grids_or_files)[0]
        if output_dir is None:
            output_dir = study_output_dir(method)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    directions = configured_directions()
    results = []
    for item in grids_or_files:
        if surface_files is None:
            surface = dipole.record_fdtd(item, dipole.BOX_HALF_WIDTH,
                                         dipole.REFINEMENT_N_THETA, dipole.REFINEMENT_N_PHI,
                                         record_probe=False)
            dipole.save_surface(surface, output_dir / "surfaces")
        else:
            print(f"Loading sphere histories: {item}", flush=True)
            surface = dipole.load_surface(item)
        if results:
            if any(int(result["grid_n"]) == int(surface["grid_n"]) for result in results):
                raise ValueError(f"Repeated grid size {int(surface['grid_n'])} in the refinement study.")
            for key in ("center", "radius", "epsilon", "mu", "moment", "pulse_duration",
                        "n_theta", "n_phi"):
                np.testing.assert_allclose(surface[key], results[0][key],
                                           err_msg=f"Different {key} across sphere files.")
        result = evaluate_observers(surface, distances, directions)
        del surface
        np.savez_compressed(output_dir / f"observers_N{int(result['grid_n'])}.npz", **result)
        results.append(result)
    results.sort(key=lambda result: float(result["h"]), reverse=True)
    save_tables(results, output_dir)
    plot_results(results, output_dir)
    print(f"Saved observer sweep to {output_dir}", flush=True)
    return results


def nested_surface_groups(study_dir):
    """Index completed surfaces/N*/sphere_N*_theta*_phi*.npz by N and (theta, phi) counts."""
    directory = Path(study_dir)
    if (directory / "surfaces").is_dir():
        directory = directory / "surfaces"
    groups = {}
    for path in directory.glob("N*/sphere_N*_theta*_phi*.npz"):
        match = re.fullmatch(r"sphere_N(\d+)_theta(\d+)_phi(\d+)\.npz", path.name)
        if match is None or not path.is_file():
            continue
        n, theta, phi = map(int, match.groups())
        if path.parent.name != f"N{n}":
            raise ValueError(f"Yee grid in filename does not match its directory: {path}")
        sampling = theta, phi
        group = groups.setdefault(n, {})
        if sampling in group:
            raise ValueError(f"Duplicate {sampling} sphere archives at N={n} in {directory}")
        group[sampling] = path
    return dict(sorted(groups.items()))


def fixed_sampling_files(groups):
    """Select the spatial study's angular sampling from each supplied Yee grid."""
    sampling = dipole.REFINEMENT_N_THETA, dipole.REFINEMENT_N_PHI
    missing = [n for n, files in groups.items() if sampling not in files]
    if missing:
        raise ValueError(f"Missing sphere sampling {sampling} at N={missing}")
    return [files[sampling] for files in groups.values()]


def saved_surface_files(directory=None, grids=None):
    """Select the requested Yee grids before loading any saved field histories."""
    if directory is None:
        study = dipole.refinement_output_dir()
        far = study.parent / "far_grid_refinement" / "surfaces"
        # The finished nested study has a fixed location independent of the solver's absorber.
        nested_dirs = (far, study / "surfaces")
        directories = (study / "surfaces", far)  # Historical flat-file lookup order.
    else:
        directory = Path(directory)
        nested_dirs = (directory,)
        directories = (directory / "surfaces" if (directory / "surfaces").is_dir() else directory,)
    for folder in nested_dirs:
        groups = nested_surface_groups(folder)
        if groups:
            counts = selected_counts(grids, groups)
            print(f"Available N: {list(groups)}. Selected N: {counts}.")
            return fixed_sampling_files({n: groups[n] for n in counts})
    for directory in directories:
        files = sorted(directory.glob("sphere_N*_theta*_phi*.npz"))
        if files:
            by_n = {}
            for path in files:
                n = int(path.stem.split("_")[1][1:])
                by_n.setdefault(n, []).append(path)
            counts = selected_counts(grids, by_n)
            print(f"Available N: {sorted(by_n)}. Selected N: {counts}.")
            files = [path for n in counts for path in by_n[n]]
            angular_grids = {path.stem.partition("_theta")[2] for path in files}
            if len(angular_grids) > 1:
                raise ValueError(f"Multiple angular grids in {directory}. "
                                 "Select one set with --surface-files.")
            print(f"Replaying {len(files)} saved sphere archives from {directory}", flush=True)
            return files
    raise FileNotFoundError(f"No saved sphere archives in {', '.join(map(str, directories))}. "
                            "Use --study-dir or --surface-files to select another location.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument("--surface-files", nargs="+", type=Path)
    sources.add_argument("--study-dir", type=Path, help="study directory or its surfaces subdirectory")
    parser.add_argument("--grids", nargs="+", type=int, metavar="N",
                        help="override SELECTED_N, e.g. --grids 128 208")
    parser.add_argument("--distances", nargs="+", type=float)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--plot-only", action="store_true")
    args = parser.parse_args()
    grids = SELECTED_N if args.grids is None else args.grids
    if args.plot_only:
        output_dir = args.output_dir or dipole.refinement_output_dir()
        results = load_results(output_dir, include_histories=True, grids=grids)
        save_tables(results, output_dir)
        plot_results(results, output_dir)
        print(f"Saved observer plots to {output_dir}", flush=True)
        return
    files = args.surface_files
    if files is None:
        files = saved_surface_files(args.study_dir, grids)
    elif args.grids is not None:
        by_n = {}
        for path in files:
            with np.load(path, allow_pickle=False) as archive:
                n = int(archive["grid_n"])
            by_n.setdefault(n, []).append(path)
        files = [path for n in selected_counts(args.grids, by_n) for path in by_n[n]]
    run_observer_sweep(args.output_dir, surface_files=files, distances=args.distances)


if __name__ == "__main__":
    main()
