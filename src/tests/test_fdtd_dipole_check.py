"""Check dipole deposition, genuine Yee evolution, convergence and boundary sensitivity."""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"fdtd"))
import fdtd_dipole_check as check
import yee_solver


class FDTDDipoleCheck(unittest.TestCase):
    def test_saved_sphere_reuses_recorded_source_without_solving(self):
        with patch.multiple(check, CENTER=(.02, -.01, .01), P0=(.5, 1., -.5),
                            PULSE_DURATION=.8, EPSILON=1.5), \
             contextlib.redirect_stdout(io.StringIO()):
            surface = check.record_fdtd(24, 1., 4, 8, record_probe=False)
            original = check.check_far_field(surface)
        with tempfile.TemporaryDirectory() as directory:
            with contextlib.redirect_stdout(io.StringIO()):
                path = check.save_surface(surface, Path(directory)/"surfaces")
            restored = check.load_surface(path)
            for key in ("points", "weights", "times", "electric", "magnetic", "moment"):
                np.testing.assert_array_equal(restored[key], surface[key])
            with patch.multiple(check, CENTER=(.3, .2, .1), P0=(2., 3., 4.),
                                PULSE_DURATION=5., EPSILON=4.), \
                 patch.object(check, "record_fdtd", side_effect=AssertionError("Unexpected solve")), \
                 patch.object(check, "configure_grid", side_effect=AssertionError("Unexpected plan")), \
                 contextlib.redirect_stdout(io.StringIO()):
                repeated = check.check_far_field(restored)
                check.run_refinement(Path(directory)/"reused", surface_files=[path])
            for key in ("electric", "magnetic", "reference_electric", "reference_magnetic"):
                np.testing.assert_array_equal(repeated[key], original[key])
            self.assertTrue((Path(directory)/"reused/direction_errors.pdf").exists())

    def test_random_observers_are_reproducible_unit_vectors(self):
        directions = check.random_directions(6, 2026)
        self.assertEqual(directions.shape, (6, 3))
        np.testing.assert_allclose(np.linalg.norm(directions, axis=1), 1.)
        np.testing.assert_array_equal(directions, check.random_directions(6, 2026))
        self.assertEqual(check.random_directions(0, 2026).shape, (0, 3))

    def test_order_from_exact_errors_on_unequal_grids(self):
        h = 2 / np.array([128, 208, 288])
        self.assertAlmostEqual(check.estimate_order(h, 0.7 * h**1.75), 1.75)
        self.assertTrue(np.isnan(check.estimate_order(h, [0.2, 0.1, 0.0])))
        self.assertTrue(np.isnan(check.estimate_order(h[:1], [0.2])))

    def test_source_moment_and_position_on_staggered_grids(self):
        # Off-grid source tests the two-point weights in every direction.
        with patch.object(check, "CENTER", (.023, -.017, .031)):
            for count in (24, 40):
                h, dt, time = 2/count, .017, .28
                nodes = np.linspace(-1., 1., count+1)
                centers = (nodes[:-1]+nodes[1:])/2
                axes = ((centers, nodes, nodes), (nodes, centers, nodes), (nodes, nodes, centers))
                rate = (check.dipole_moment(time+dt/2, check.P0, check.PULSE_DURATION)[0]
                        - check.dipole_moment(time-dt/2, check.P0, check.PULSE_DURATION)[0])/dt
                for component, coordinates in enumerate(axes):
                    xyz = np.meshgrid(*coordinates, indexing="ij", sparse=True)
                    current = check.dipole_current(*xyz, time, h, dt)[component]
                    self.assertAlmostEqual(current.sum()*h**3, rate[component], places=11)
                    for axis in range(3):
                        centroid = np.sum(current*xyz[axis])/current.sum()
                        self.assertAlmostEqual(centroid, check.CENTER[axis], places=13)

    def test_source_time_integral_matches_prescribed_moment(self):
        # Noncommensurate pulse endpoint must still leave zero final moment.
        steps, end = 87, 2.5
        dt, h = end/steps, .1
        t = (np.arange(steps)+.5)*dt
        scalar_moment_rate = np.array([
            check.dipole_current(np.array(0.), np.array(0.), np.array(0.), time, h, dt)
            for time in t]) * h**3
        accumulated = np.cumsum(scalar_moment_rate, axis=0)*dt
        prescribed = check.dipole_moment(np.arange(1, steps+1)*dt, check.P0, check.PULSE_DURATION)[0]
        np.testing.assert_allclose(accumulated, prescribed, rtol=1e-12, atol=1e-13)
        np.testing.assert_allclose(accumulated[-1], 0., atol=1e-13)

    @patch.object(check, "T_END", 2.5)  # Cover the in-box probe's full retarded-time window.
    def test_reference_fields_do_not_supply_numerical_fields(self):
        with contextlib.redirect_stdout(io.StringIO()):
            baseline = check.record_fdtd(24, 1., 8, 16)
        exact = check.exact_fields

        def wrong_reference(points, times):
            E, H = exact(points, times)
            return 7*E, -3*H

        with patch.object(check, "exact_fields", side_effect=wrong_reference), \
             patch.object(yee_solver, "solve", wraps=yee_solver.solve) as solve, \
             contextlib.redirect_stdout(io.StringIO()):
            changed = check.record_fdtd(24, 1., 8, 16)
        self.assertEqual(solve.call_count, 1)
        for key in ("electric", "magnetic", "probe_electric", "probe_magnetic"):
            np.testing.assert_array_equal(baseline[key], changed[key])
            self.assertGreater(np.linalg.norm(changed[key]), 0.)
        self.assertGreater(np.linalg.norm(baseline["surface_absolute_E"]-changed["surface_absolute_E"]), 0.)

    @patch.object(check, "T_END", 2.5)
    def test_grid_refinement_and_expanded_domain(self):
        results = []
        with contextlib.redirect_stdout(io.StringIO()):
            for count in (24, 40, 64):
                results.append(check.run_check(count, 1., 16, 32))
            expanded = check.run_check(60, 1.5, 16, 32, time_steps=results[1]["steps"])
        errors = np.array([[result[prefix+"relative_time_l2_"+field]
                            for prefix in ("surface_", "probe_", "") for field in ("E", "H")]
                           for result in results])
        print("\nFDTD refinement [surface E/H, probe E/H, reconstruction E/H]:\n", errors)
        self.assertTrue(np.all(errors[1:] < .7*errors[:-1]))
        self.assertLess(errors[-1].max(), .03)

        original = results[1]
        self.assertEqual(original["h"], expanded["h"])
        self.assertEqual(original["pml_length"], expanded["pml_length"])
        np.testing.assert_array_equal(original["times"], expanded["times"])
        for key, field in (("electric", "E"), ("magnetic", "H")):
            for prefix in ("probe_", ""):
                delta = np.linalg.norm(expanded[prefix+key]-original[prefix+key])
                reference = np.linalg.norm(original["reference_"+key])
                boundary_change = delta/reference
                print("Expanded-domain change", prefix+key, boundary_change)
                self.assertLess(boundary_change, .001)
                self.assertLess(boundary_change, .05*original[prefix+"relative_time_l2_"+field])

    @patch.object(check, "T_END", 2.5)
    def test_zero_source_and_invalid_geometry(self):
        with patch.object(check, "P0", (0., 0., 0.)), contextlib.redirect_stdout(io.StringIO()):
            result = check.run_check(24, 1., 8, 16)
        for prefix in ("surface_", "probe_", ""):
            for field in ("E", "H"):
                np.testing.assert_array_equal(result[prefix+"absolute_"+field], 0.)
                self.assertTrue(np.isnan(result[prefix+"relative_time_l2_"+field]))
        for count in (12, 20):
            with self.assertRaisesRegex(ValueError, "clearance"):
                check.record_fdtd(count)
        with patch.object(check, "POINT", check.CENTER):
            with self.assertRaisesRegex(ValueError, "POINT"):
                check.record_fdtd(24)


if __name__ == "__main__":
    unittest.main()
