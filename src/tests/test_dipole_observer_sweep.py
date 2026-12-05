"""Verify finite-distance replay using exact sphere data, without an FDTD solve."""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import dipole_observer_sweep as sweep
from analytic_dipole_check import dipole_fields
import plot_dipole_observer_sweep as plots
from sphere_error_analysis import sphere_quadrature


def write_test_surfaces(study, counts):
    center = np.zeros(3)
    moment = np.array([1., -1., 1.])
    radius, duration = .325, .8
    for n in counts:
        directory = study / "surfaces" / f"N{n}"
        directory.mkdir(parents=True)
        times = np.linspace(0, 1.5, 2*n+1)
        for m in (4, 8):
            points, normals, weights = sphere_quadrature(radius, center, m, m)
            e, h = dipole_fields(points, times, epsilon=1., mu=1., center=center,
                                 p0=moment, duration=duration)
            np.savez(directory / f"sphere_N{n}_theta{m}_phi{m}.npz",
                     points=points, normals=normals, weights=weights, electric=e, magnetic=h,
                     times=times, grid_n=n, h=2/n, dt=times[1], pulse_duration=duration,
                     moment=moment, center=center, radius=radius, epsilon=1., mu=1.,
                     pml_length=.4, pml_type="pml", n_theta=m, n_phi=m)


class ObserverSweepTest(unittest.TestCase):
    def test_plot_entry_replays_nested_surfaces_then_redraws_from_cache(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            study = Path(tmp)
            write_test_surfaces(study, (24, 32))
            stack.enter_context(patch.object(plots, "DATA_DIR", study))
            stack.enter_context(patch.object(sys, "argv", ["plot_dipole_observer_sweep.py"]))
            stack.enter_context(patch.object(sweep.dipole, "REFINEMENT_N_THETA", 8))
            stack.enter_context(patch.object(sweep.dipole, "REFINEMENT_N_PHI", 8))
            stack.enter_context(patch.object(sweep.dipole, "OBSERVER_DISTANCES", (.5, 5.)))
            stack.enter_context(patch.object(sweep, "configured_directions", return_value=[(1, 1, 1)]))
            stack.enter_context(patch.object(sweep.dipole, "record_fdtd", side_effect=AssertionError))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            plots.main()
            out = study / "observer_plots"
            stems = ["convergence", "convergence_near_far", "distance_errors", "angular_errors", "sphere_exact_N32",
                     "pulse_errors/direction01_d0p5", "pulse_errors/direction01_d5"]
            for stem in stems:
                for ext in (".pdf", ".png"):
                    self.assertGreater((out / (stem+ext)).stat().st_size, 0)
            original = (out / "angular_errors.csv").read_bytes()
            (out / "angular_errors.pdf").unlink()
            with patch.object(sweep, "evaluate_observers", side_effect=AssertionError("cache miss")):
                plots.main()
            self.assertTrue((out / "angular_errors.pdf").is_file())
            self.assertEqual((out / "angular_errors.csv").read_bytes(), original)

    def test_manual_grid_selection_limits_figures_and_tables(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            study = Path(tmp)
            write_test_surfaces(study, (24, 32, 40))
            out = study / "observer_plots"
            out.mkdir()
            sentinel = out / "convergence.pdf"
            sentinel.write_bytes(b"full study")
            stack.enter_context(patch.object(plots, "DATA_DIR", study))
            stack.enter_context(patch.object(plots, "SELECTED_N", (40,)))
            stack.enter_context(patch.object(sweep.dipole, "REFINEMENT_N_THETA", 8))
            stack.enter_context(patch.object(sweep.dipole, "REFINEMENT_N_PHI", 8))
            stack.enter_context(patch.object(sweep.dipole, "OBSERVER_DISTANCES", (.5,)))
            stack.enter_context(patch.object(sweep, "configured_directions", return_value=[(1, 1, 1)]))
            stack.enter_context(patch.object(sweep.dipole, "record_fdtd", side_effect=AssertionError))
            draw = stack.enter_context(patch.object(plots, "plot_results"))
            stack.enter_context(patch("dipole_angular_comparison._plot_errors"))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            stack.enter_context(contextlib.redirect_stderr(io.StringIO()))

            for args, selected, folder in ((["--grids", "32", "24"], [24, 32], "N24_32"),
                                           ([], [40], "N40")):
                with self.subTest(args=args), patch.object(sys, "argv", ["plot.py", *args]):
                    plots.main()
                    plotted = draw.call_args.args[0]
                    self.assertEqual([int(record["grid_n"]) for record in plotted], selected)
                    spatial = np.loadtxt(out / folder / "errors.csv", delimiter=",", skiprows=1, ndmin=2)
                    angular = np.loadtxt(out / folder / "angular_errors.csv", delimiter=",", skiprows=1, ndmin=2)
                    np.testing.assert_array_equal(np.unique(spatial[:, 0]), selected)
                    np.testing.assert_array_equal(np.unique(angular[:, 0]), [max(selected)])
                    orders = np.loadtxt(out / folder / "orders.csv", delimiter=",", skiprows=1, ndmin=2)
                    if len(selected) == 1:
                        self.assertTrue(np.isnan(orders[0, -2:]).all())
                    else:
                        ratios = spatial[0, -2:] / spatial[1, -2:]
                        np.testing.assert_allclose(orders[0, -2:], np.log(ratios)/np.log(spatial[0, 1]/spatial[1, 1]))
                    self.assertEqual(sentinel.read_bytes(), b"full study")

            with patch.object(sys, "argv", ["plot.py", "--grids", "24", "999"]), \
                 patch.object(sweep, "evaluate_observers", side_effect=AssertionError), \
                 self.assertRaises((ValueError, SystemExit)):
                plots.main()
            self.assertEqual(draw.call_count, 2)

    def test_nested_study_uses_all_grids_at_one_angular_sampling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            active = root / "dipole_distance_sweep_pml"
            full = root / "far_grid_refinement"
            (active / "surfaces").mkdir(parents=True)
            (active / "surfaces" / "sphere_N24_theta128_phi128.npz").touch()
            expected = []
            for n in (48, 160):
                folder = full / "surfaces" / f"N{n}"
                folder.mkdir(parents=True)
                for m in (64, 128, 256):
                    path = folder / f"sphere_N{n}_theta{m}_phi{m}.npz"
                    path.touch()
                    if m == 128:
                        expected.append(path)
            with patch.object(sweep.dipole, "refinement_output_dir", return_value=active):
                self.assertEqual(sweep.saved_surface_files(), expected)
                self.assertEqual(sweep.saved_surface_files(full / "surfaces"), expected)
                self.assertEqual(sorted(sweep.nested_surface_groups(full)[160]),
                                 [(64, 64), (128, 128), (256, 256)])
                expected[-1].unlink()
                self.assertEqual(sweep.saved_surface_files(full, grids=48), expected[:1])
                with self.assertRaisesRegex(ValueError, "Available N"):
                    sweep.saved_surface_files(full, grids=[999])
                with self.assertRaisesRegex(ValueError, "Missing sphere sampling"):
                    sweep.saved_surface_files(full)

    def test_default_replay_discovers_archives_in_one_study(self):
        with tempfile.TemporaryDirectory() as tmp:
            study = Path(tmp) / "dipole_distance_sweep_cpml"
            historical = study.parent / "far_grid_refinement" / "surfaces"
            historical.mkdir(parents=True)
            current = study / "surfaces"
            current.mkdir(parents=True)
            names = ["sphere_N128_theta128_phi128.npz", "sphere_N272_theta128_phi128.npz"]
            for name in names:
                (historical / name).touch()
            with patch.object(sweep.dipole, "refinement_output_dir", return_value=study), \
                 patch.object(sweep.dipole, "refinement_grid_counts", side_effect=AssertionError), \
                 patch.object(sweep, "run_observer_sweep") as run, \
                 patch.object(sweep, "SELECTED_N", None), \
                 patch.object(sys, "argv", ["dipole_observer_sweep.py"]):
                sweep.main()
                self.assertEqual(run.call_args.kwargs["surface_files"], [historical / name for name in names])
                (current / names[0]).touch()
                sweep.main()
                self.assertEqual(run.call_args.kwargs["surface_files"], [current / names[0]])
                (current / "sphere_N128_theta48_phi48.npz").touch()
                with self.assertRaisesRegex(ValueError, "Multiple angular grids"):
                    sweep.main()

    def test_exact_sphere_reconstructs_near_and_distant_observers(self):
        # An off-center, non-default dipole checks that saved metadata are used.
        center, radius = np.array((.1, -.02, .04)), .325
        ntheta, nphi = 64, 128
        theta = (np.arange(ntheta) + .5)*np.pi/ntheta
        phi = np.arange(nphi)*2*np.pi/nphi
        th, ph = np.meshgrid(theta, phi, indexing="ij")
        normals = np.column_stack(((np.sin(th)*np.cos(ph)).ravel(),
                                   (np.sin(th)*np.sin(ph)).ravel(), np.cos(th).ravel()))
        edges = np.linspace(0, np.pi, ntheta+1)
        weights = np.repeat(radius**2*(2*np.pi/nphi)*(-np.diff(np.cos(edges))), nphi)
        times = np.linspace(0, 1.4, 281)
        points = center + radius*normals
        moment, duration = (.6, -.8, .3), .7
        electric, magnetic = dipole_fields(points, times, epsilon=1., mu=1.,
                                           center=center, p0=moment, duration=duration)
        surface = dict(times=times, electric=electric, magnetic=magnetic,
                       points=points, normals=normals, weights=weights,
                       center=center, radius=radius, moment=moment, pulse_duration=duration,
                       epsilon=1., mu=1., grid_n=40, h=.05, dt=.005,
                       n_theta=ntheta, n_phi=nphi)
        with patch("fdtd_dipole_check.record_fdtd", side_effect=AssertionError("Unexpected solve")), \
             contextlib.redirect_stdout(io.StringIO()):
            result = sweep.evaluate_observers(surface, (.45, 8.), ((2, 3, 1), (3, -2, 1)))
        self.assertEqual(result["electric"].shape, (2, 2, 281, 3))
        np.testing.assert_allclose(np.linalg.norm(result["points"]-center, axis=-1),
                                   np.repeat([[.45], [8.]], 2, axis=1))
        relative_times = result["times"] - result["distances"][:, None]
        np.testing.assert_allclose(relative_times[0], relative_times[1], atol=2e-15)
        self.assertLess(result["relative_time_l2"].max(), .005)
        for field, name in enumerate(("electric", "magnetic")):
            difference = result[name] - result["reference_"+name]
            numerator = np.trapezoid(np.sum(difference**2, axis=-1), dx=.005, axis=-1)
            denominator = np.trapezoid(np.sum(result["reference_"+name]**2, axis=-1),
                                       dx=.005, axis=-1)
            np.testing.assert_allclose(result["relative_time_l2"][:, :, field],
                                       np.sqrt(numerator/denominator), rtol=1e-12)
        # No observation on or inside the sphere is admissible.
        for invalid in ((radius,), (.45, .4)):
            with self.assertRaises(ValueError):
                sweep.evaluate_observers(surface, invalid, ((1, 1, 1),))


if __name__ == "__main__":
    unittest.main()
