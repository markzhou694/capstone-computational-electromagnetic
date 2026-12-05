"""Check that both preview volumes use the solver's material and Ex locations."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import fdtd_3d
import plot_gaussian_epsilon as preview
import yee_solver


class GaussianPreviewTests(unittest.TestCase):
    def test_manual_rectangular_mesh_and_active_callable(self):
        def active_epsilon(x, y, z):
            return 3 + 0.1*x + 0.2*y - 0.05*z

        bounds = ((-0.5, 0.5), (-0.25, 0.75), (0.0, 0.8))
        cells = (8, 6, 10)
        settings = dict(fdtd_3d.get_simulation_settings(), bounds=bounds,
                        cells=cells, epsilon=active_epsilon)
        with patch.object(fdtd_3d, "AUTO_GRID", False):
            axes, raw, active = preview.sample_epsilon(settings=settings)
        x, y, z = [np.linspace(lo, hi, n + 1) for (lo, hi), n in zip(bounds, cells)]
        expected_axes = ((x[:-1] + x[1:]) / 2, y, z)
        for actual, expected in zip(axes, expected_axes):
            np.testing.assert_array_equal(actual, expected)
        xyz = np.meshgrid(*expected_axes, indexing="ij", sparse=True)
        np.testing.assert_allclose(active, active_epsilon(*xyz))
        self.assertEqual(raw.shape, (8, 7, 11))

    def test_graded_gaussian_matches_native_yee_material(self):
        bounds = ((-0.5, 0.5),) * 3
        with patch.multiple(fdtd_3d, MATERIAL_SHAPE="graded_ellipsoid",
                            SPHERE_CENTER=(0., 0., 0.), SPHERE_RADIUS=0.3,
                            SPHERE_EPSILON=1.5, DEFAULT_EPSILON=1.,
                            EPSILON_SMOOTHING_SIGMA=0.04, AUTO_GRID=True):
            settings = dict(fdtd_3d.get_simulation_settings(), bounds=bounds, cells=(16,)*3)
            with patch.object(fdtd_3d, "configure_grid", return_value={"cells": (24,)*3}) as planner:
                axes, raw, active = preview.sample_epsilon(settings=settings)
            self.assertEqual(planner.call_count, 1)
            self.assertIs(planner.call_args.kwargs["apply"], False)
            self.assertEqual(tuple(map(len, axes)), (24, 25, 25))
            xyz = np.meshgrid(*axes, indexing="ij", sparse=True)
            expected = yee_solver.sample_material(settings["epsilon"], [xyz], "epsilon")[0]
            np.testing.assert_array_equal(active, expected)
            np.testing.assert_array_equal(raw, fdtd_3d.epsilon(*xyz))
            self.assertGreater(np.max(np.abs(active - raw)), 0.)

    def test_zero_width_keeps_raw_material_and_explicit_preview_resolution(self):
        with patch.multiple(fdtd_3d, AUTO_GRID=True, EPSILON_SMOOTHING_SIGMA=0.,
                            MATERIAL_SHAPE="ellipsoid", SPHERE_CENTER=(0., 0., 0.),
                            SPHERE_RADIUS=0.3, SPHERE_EPSILON=1.5, DEFAULT_EPSILON=1.):
            settings = dict(fdtd_3d.get_simulation_settings(), bounds=((-0.5, 0.5),)*3)
            with patch.object(fdtd_3d, "configure_grid", side_effect=AssertionError("Unexpected planning")):
                _, raw, active = preview.sample_epsilon(17, settings=settings)
            self.assertEqual(raw.shape, (17, 18, 18))
            np.testing.assert_array_equal(np.unique(raw), [1., 1.5])
            np.testing.assert_array_equal(active, raw)


if __name__ == "__main__":
    unittest.main()
