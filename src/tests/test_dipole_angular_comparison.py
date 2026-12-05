"""Check fixed-grid angular replay without solving a 3D grid."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import dipole_angular_comparison as angular
from analytic_dipole_check import dipole_fields
from sphere_error_analysis import sphere_quadrature


class AngularComparisonTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def archive(self, n, name=None, **changes):
        center = np.array((.02, -.03, .04))
        radius = .325
        points, normals, weights = sphere_quadrature(radius, center, n, n)
        times = np.linspace(0, 1.5, 151)
        moment, duration = np.array((1., -1., 1.)), .8
        electric, magnetic = dipole_fields(points, times, epsilon=1., mu=1.,
                                           center=center, p0=moment, duration=duration)
        archive = dict(grid_n=48, h=2/48, dt=.01, times=times, center=center, radius=radius,
                       moment=moment, pulse_duration=duration, epsilon=1., mu=1.,
                       n_theta=n, n_phi=n, points=points, normals=normals, weights=weights,
                       pml_length=.4, pml_type="cpml", cpml_kappa_max=1., cpml_alpha_max=.05,
                       electric=electric, magnetic=magnetic)
        archive.update(changes)
        path = self.folder / (name or f"surface_{n}.npz")
        np.savez(path, **archive)
        return path

    def test_sphere_error_uses_vectors_and_the_exact_denominator(self):
        with np.load(self.archive(8)) as data:
            surface = dict(data)
        np.testing.assert_allclose(angular.sphere_exact_metrics(surface)["relative"], 0.)
        # A reversed field has the same magnitude at every point but a 200% vector error.
        surface["electric"] *= -1
        surface["magnetic"] *= 1.05
        np.testing.assert_allclose(angular.sphere_exact_metrics(surface)["relative"],
                                   [2., .05, 2., .05], atol=1e-13)

    def test_reconstruct_and_save_by_angular_size(self):
        files = [self.archive(n) for n in (16, 8)]
        output = self.folder / "angular"
        results = angular.compare_angular_surfaces(files, output, distances=[2.],
                                                   directions=[(2, 3, 1)])
        self.assertEqual([int(r["n_theta"]) for r in results], [8, 16])
        fine = results[-1]
        np.testing.assert_allclose(results[0]["reference_electric"], fine["reference_electric"])
        np.testing.assert_allclose(results[0]["reference_magnetic"], fine["reference_magnetic"])
        self.assertTrue((fine["relative_time_l2"] < results[0]["relative_time_l2"]).all())
        for result in results:
            n = int(result["n_theta"])
            with np.load(output / f"angular_observers_N48_theta{n}_phi{n}.npz") as saved:
                for key in ("electric", "magnetic", "reference_electric", "reference_magnetic",
                            "relative_time_l2"):
                    np.testing.assert_array_equal(saved[key], result[key])
        with (output / "angular_errors.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 2)
        self.assertEqual(float(rows[-1]["relative_l2_H"]), float(fine["relative_time_l2"][0, 0, 1]))
        self.assertTrue((output / "angular_errors.pdf").is_file())
        self.assertTrue((output / "angular_errors.png").is_file())
        self.assertFalse(list(output.glob("observers_N*.npz")))

        plots = self.folder / "figures"
        with patch.object(angular.sweep, "evaluate_observers", side_effect=AssertionError):
            redrawn = angular.redraw_angular_comparison(output, plots, surface_files=files)
        self.assertEqual([int(r["n_theta"]) for r in redrawn], [8, 16])
        self.assertEqual((plots / "angular_errors.csv").read_bytes(),
                         (output / "angular_errors.csv").read_bytes())
        self.assertTrue((plots / "angular_errors.pdf").is_file())
        with self.assertRaisesRegex(FileNotFoundError, "Missing angular observer archive"):
            angular.redraw_angular_comparison(output, plots, surface_files=[*files, self.archive(4)])
        saved_path = output / "angular_observers_N48_theta8_phi8.npz"
        with np.load(saved_path) as data:
            changed = dict(data)
        changed["moment"] = -changed["moment"]
        np.savez(saved_path, **changed)
        with self.assertRaisesRegex(ValueError, "Different moment"):
            angular.redraw_angular_comparison(output, plots, surface_files=files)

    def test_reject_mismatched_runs_before_loading_fields(self):
        first = self.archive(8)
        for setting in ({"grid_n": 50}, {"center": [0, 0, 0]}, {"moment": [0, 0, 1]},
                        {"times": np.linspace(0, 1.4, 151)}, {"pml_type": "pml"},
                        {"cpml_alpha_max": .15}, {"weights": np.ones(16)}):
            with self.subTest(changes=setting), patch.object(angular.dipole, "load_surface",
                                                             side_effect=AssertionError):
                second = self.archive(4, **setting)
                with self.assertRaises(ValueError):
                    angular.compare_angular_surfaces([first, second], self.folder)


if __name__ == "__main__":
    unittest.main()
