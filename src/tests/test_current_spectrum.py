"""Independent integral checks for the source's spectral-energy cutoff."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
from freq import energy_cutoff, estimate_grid_spacing, material_speed_bounds


class EnergyCutoffTests(unittest.TestCase):
    def test_constant_density_on_nonuniform_grid(self):
        frequency = np.array([0.0, 0.1, 0.4, 0.8, 1.0])
        cutoff, retained = energy_cutoff(frequency, np.ones(5), 0.75)
        # Integral of 1 from 0 to f is f, regardless of grid spacing.
        np.testing.assert_allclose(retained, frequency)
        self.assertEqual(cutoff, 0.8)

    def test_linear_density_and_amplitude_phase_invariance(self):
        frequency = np.array([0.0, 0.1, 0.4, 0.8, 1.0])
        spectrum = np.sqrt(2 * frequency)
        cutoff, retained = energy_cutoff(frequency, spectrum, 0.5)
        # Integral of 2*f is f**2; the trapezoidal rule is exact here.
        np.testing.assert_allclose(retained, frequency**2)
        self.assertEqual(cutoff, 0.8)
        for scale in (1e-100, 1e100):
            altered = scale * spectrum * np.exp(3j * frequency)
            other_cutoff, other_retained = energy_cutoff(frequency, altered, 0.5)
            self.assertEqual(other_cutoff, cutoff)
            np.testing.assert_allclose(other_retained, retained)

    def test_99_percent_returns_first_node_meeting_target(self):
        frequency = np.linspace(0, 1, 1001)
        cutoff, retained = energy_cutoff(frequency, np.ones_like(frequency), 0.99)
        index = np.searchsorted(frequency, cutoff)
        self.assertGreaterEqual(retained[index], 0.99)
        self.assertLess(retained[index - 1], 0.99)
        self.assertAlmostEqual(cutoff, 0.99, places=3)

    def test_zero_and_invalid_inputs(self):
        self.assertEqual(energy_cutoff([0, 1], [0, 0]), (None, None))
        for fraction in (0, -1, 1.1, np.nan):
            with self.assertRaises(ValueError):
                energy_cutoff([0, 1], [1, 1], fraction)
        for frequency, spectrum in [([0], [1]), ([0, 0], [1, 1]),
                                    ([1, 2], [1, 1]), ([0, 1], [1]),
                                    ([0, 1], [1, np.nan])]:
            with self.assertRaises(ValueError):
                energy_cutoff(frequency, spectrum)


class GridSpacingTests(unittest.TestCase):
    def test_small_tolerance_agrees_with_exact_axis_dispersion(self):
        f_max, tolerance, distance, cfl = 4.75, 0.01, 0.325, 0.95
        for c_min, c_max in [(1.0, 1.0), (0.5, 1.0), (0.4, 2.0)]:
            h = estimate_grid_spacing(f_max, tolerance, distance, c_min, c_max, cfl)
            dt = cfl * h / (c_max * np.sqrt(3))
            numerical_k = 2 / h * np.arcsin(np.sin(np.pi * f_max * dt) / (c_min * dt / h))
            exact_k = 2 * np.pi * f_max / c_min
            exact_phase_error = abs(numerical_k - exact_k) * distance
            np.testing.assert_allclose(exact_phase_error, np.deg2rad(tolerance), rtol=1e-3)

    def test_scaling_and_invalid_parameters(self):
        h = estimate_grid_spacing(4.75, 5, 0.325, 1, 1, 0.95)
        self.assertAlmostEqual(estimate_grid_spacing(4.75, 1.25, 0.325, 1, 1, 0.95), h / 2)
        self.assertAlmostEqual(estimate_grid_spacing(4.75, 5, 1.3, 1, 1, 0.95), h / 2)
        self.assertAlmostEqual(estimate_grid_spacing(9.5, 5, 0.325, 1, 1, 0.95), h / np.sqrt(8))
        for values in [(0, 5, .325, 1, 1, .95), (4.75, -1, .325, 1, 1, .95),
                       (4.75, 5, 0, 1, 1, .95), (4.75, 5, .325, np.nan, 1, .95),
                       (4.75, 5, .325, 1, 1, 1.1), (4.75, 5, .325, 2, 1, .95)]:
            with self.assertRaises(ValueError):
                estimate_grid_spacing(*values)


class MaterialSpeedTests(unittest.TestCase):
    bounds = ((-1, 1),) * 3
    cells = (4, 6, 8)

    def test_constant_and_piecewise_materials(self):
        self.assertEqual(material_speed_bounds(2, 8, self.bounds, self.cells), (.25, .25))
        epsilon = lambda x, y, z: np.where(x < 0, 4.0, 1.0)
        mu = lambda x, y, z: np.where(y < 0, 9.0, 1.0)
        np.testing.assert_allclose(material_speed_bounds(epsilon, mu, self.bounds, self.cells),
                                   (1 / 6, 1))

    def test_separate_extrema_are_conservative(self):
        epsilon = lambda x, y, z: np.where(x < 0, 4.0, 1.0)
        mu = lambda x, y, z: np.where(x < 0, 1.0, 4.0)
        # Pointwise speed is .5 everywhere; separate extrema bound it by [.25,1].
        self.assertEqual(material_speed_bounds(epsilon, mu, self.bounds, self.cells), (.25, 1))

    def test_native_yee_sampling_and_invalid_materials(self):
        e_shapes, h_shapes = [], []
        def epsilon(x, y, z):
            e_shapes.append(np.broadcast_shapes(x.shape, y.shape, z.shape))
            return 1.0
        def mu(x, y, z):
            h_shapes.append(np.broadcast_shapes(x.shape, y.shape, z.shape))
            return 1.0
        material_speed_bounds(epsilon, mu, self.bounds, self.cells)
        self.assertEqual(e_shapes, [(4, 7, 9), (5, 6, 9), (5, 7, 8)])
        self.assertEqual(h_shapes, [(5, 6, 8), (4, 7, 8), (4, 6, 9)])
        for value in [0, -1, np.nan, 1j]:
            with self.assertRaises(ValueError):
                material_speed_bounds(value, 1, self.bounds, self.cells)


if __name__ == "__main__":
    unittest.main()
