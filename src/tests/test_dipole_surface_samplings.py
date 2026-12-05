"""Check independent angular samplings of a single Yee solve and their saved layout."""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import fdtd_dipole_check as dipole
from field_extraction import trilinear_sampler


class DipoleSurfaceSamplingsTest(unittest.TestCase):
    def test_prepared_stencil_on_nonuniform_axes_and_endpoints(self):
        axes = ([-1., -.2, .1, 1.], [-2., -.3, .7], [1., 1.6, 2.])
        points = np.array([[-.4, -.2, 1.7], [.5, -.35, 1.6], [1., -2., 2.]])
        x, y, z = np.meshgrid(*axes, indexing="ij")
        # Trilinear interpolation exactly reproduces each multilinear polynomial.
        def polynomial(x, y, z):
            return 3 + 2*x*y - 4*z + (1 + 1j)*x*y*z

        sample = trilinear_sampler(axes, points)
        for factor in (1., -2.):
            np.testing.assert_allclose(sample(factor*polynomial(x, y, z)),
                                       factor*polynomial(*points.T), atol=2e-14)
        with self.assertRaisesRegex(ValueError, "shape"):
            sample(np.ones((2, 2, 2)))
        with self.assertRaisesRegex(ValueError, "outside"):
            trilinear_sampler(axes, [[1.01, .5, 1.5]])

    def test_disk_histories_equal_separately_recorded_fields(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            directory = Path(temp)
            grids = [(4, 8), (10, 10)]
            with patch.object(dipole, "timed_solve", wraps=dipole.timed_solve) as solve, \
                 patch.object(dipole, "exact_fields", side_effect=AssertionError("Unexpected reference")):
                paths = dipole.record_fdtd_samplings(24, 1., [grids[0], 10], directory)
            self.assertEqual(solve.call_count, 1)
            self.assertEqual(set(directory.iterdir()), set(paths))
            for path, (n_theta, n_phi) in zip(paths, grids):
                stored = dipole.load_surface(path)
                reference = dipole.record_fdtd(24, 1., n_theta, n_phi, record_probe=False)
                self.assertEqual(stored["electric"].dtype, np.float64)
                self.assertEqual(stored["electric"].shape, (len(stored["times"]), n_theta*n_phi, 3))
                self.assertGreater(np.linalg.norm(stored["electric"]), 0.)
                for key in ("electric", "magnetic", "times", "points", "weights", "normals"):
                    np.testing.assert_array_equal(stored[key], reference[key])
                self.assertAlmostEqual(stored["weights"].sum(), 4*np.pi*stored["radius"]**2)
                # This exercises the public archive replay path without a fresh solve.
                observer = dipole.check_far_field(stored, point=np.array([.5, 0., 0.]))
                self.assertTrue(np.isfinite(observer["relative_time_l2_E"]))

    def test_interrupted_solver_removes_staging_files(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            with patch.object(dipole, "timed_solve", side_effect=KeyboardInterrupt), \
                 self.assertRaises(KeyboardInterrupt):
                dipole.record_fdtd_samplings(24, 1., [8, 10], temp)
            self.assertEqual(list(Path(temp).iterdir()), [])

    def test_study_replays_finest_mesh_and_resumes_only_matching_runs(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()), \
             patch.multiple(dipole, GRID_N=24, REFINEMENT_CELL_OFFSETS=(0, 2),
                            ANGULAR_SAMPLINGS=(4, 8, 12), PULSE_DURATION=.15, T_END=.72,
                            EXTRA_DIRECTIONS=(), RANDOM_DIRECTION_COUNT=0):
            output = Path(temp)
            with patch.object(dipole, "timed_solve", wraps=dipole.timed_solve) as solve:
                dipole.cli(["--output-dir", str(output)])
            self.assertEqual([call.kwargs["cells"] for call in solve.call_args_list],
                             [(24, 24, 24), (26, 26, 26)])
            self.assertFalse(list(output.rglob("*.pdf")))
            self.assertFalse(list(output.rglob("*observers*.npz")))
            with patch.object(dipole, "timed_solve", side_effect=AssertionError("Repeated Yee solve")):
                results = dipole.run_angular_study(output, distances=(.5,))
            for n in (24, 26):
                directory = output / "surfaces" / f"N{n}"
                self.assertEqual({p.name for p in directory.iterdir()},
                                 {f"sphere_N{n}_theta{m}_phi{m}.npz" for m in (4, 8, 12)})
            self.assertEqual([int(result["grid_n"]) for result in results], [26, 26, 26])
            self.assertEqual([int(result["n_theta"]) for result in results], [4, 8, 12])
            self.assertFalse((output / "finest_N24").exists())
            finest = output / "finest_N26"
            self.assertGreater((finest / "angular_errors.pdf").stat().st_size, 0)
            table = np.genfromtxt(finest / "angular_errors.csv", delimiter=",", names=True)
            np.testing.assert_array_equal(table["N"], [26, 26, 26])
            recorded_errors = np.array([r["relative_time_l2"][0, 0] for r in results])
            np.testing.assert_allclose(table["relative_l2_E"], recorded_errors[:, 0])
            np.testing.assert_allclose(table["relative_l2_H"], recorded_errors[:, 1])
            with patch.object(dipole, "timed_solve", side_effect=AssertionError("Repeated Yee solve")):
                repeated = dipole.run_angular_study(output, distances=(.5,))
                np.testing.assert_array_equal([r["relative_time_l2"][0, 0] for r in repeated],
                                              recorded_errors)
                with patch.object(dipole, "P0", (1., 0., 0.)), \
                     self.assertRaisesRegex(ValueError, "moment differs"):
                    dipole.run_angular_study(output, distances=(.5,))


if __name__ == "__main__":
    unittest.main()
