"""Independent PDE and refinement checks for the analytic-dipole entry point."""

from importlib import import_module
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import analytic_dipole_check as check
near_to_far = import_module("near-to-far-field")


class AnalyticDipoleCheck(unittest.TestCase):
    def test_moment_derivatives_and_support(self):
        times, step = np.linspace(.1, .9, 21), 1e-4
        p, first, second = check.dipole_moment(times)
        before = check.dipole_moment(times-step)[0]
        after = check.dipole_moment(times+step)[0]
        np.testing.assert_allclose(first, (after-before)/(2*step), rtol=2e-6, atol=2e-6)
        np.testing.assert_allclose(second, (after-2*p+before)/step**2, rtol=2e-6, atol=2e-5)
        for values in check.dipole_moment(np.array([-1., 0., 1., 2.])):
            np.testing.assert_array_equal(values, 0.0)

    def test_maxwell_equations_in_nonunit_medium(self):
        # Away from the dipole: curl E = -mu H_t, curl H = epsilon E_t.
        # Approximate derivatives independently in Cartesian space and time.
        with patch.multiple(check, EPSILON=2.25, MU=4.0):
            point = np.array([.45, .10, .05])
            t, step = 2.0, 1e-5
            grad_E, grad_H = np.zeros((3, 3)), np.zeros((3, 3))
            for axis in range(3):
                offset = np.eye(3)[axis]*step
                E, H = check.dipole_fields([point+offset, point-offset], [t])
                grad_E[axis] = (E[0, 0]-E[0, 1])/(2*step)
                grad_H[axis] = (H[0, 0]-H[0, 1])/(2*step)
            E, H = check.dipole_fields([point], [t+step, t-step])
            E_t, H_t = (E[0, 0]-E[1, 0])/(2*step), (H[0, 0]-H[1, 0])/(2*step)
            curl_E = np.array([grad_E[1, 2]-grad_E[2, 1], grad_E[2, 0]-grad_E[0, 2],
                               grad_E[0, 1]-grad_E[1, 0]])
            curl_H = np.array([grad_H[1, 2]-grad_H[2, 1], grad_H[2, 0]-grad_H[0, 2],
                               grad_H[0, 1]-grad_H[1, 0]])
            self.assertGreater(np.linalg.norm(E_t), 1.0)  # Nontrivial fields.
            self.assertGreater(np.linalg.norm(H_t), 1.0)
            residual_E = np.linalg.norm(curl_E+check.MU*H_t)/np.linalg.norm(check.MU*H_t)
            residual_H = np.linalg.norm(curl_H-check.EPSILON*E_t)/np.linalg.norm(check.EPSILON*E_t)
            self.assertLess(max(residual_E, residual_H), 1e-6)

    def test_exact_field_causality(self):
        distance = np.linalg.norm(np.array(check.POINT)-check.CENTER)
        c = 1/np.sqrt(check.EPSILON*check.MU)
        times = [0., distance/c-.01, distance/c+check.PULSE_DURATION+.01]
        for field in check.dipole_fields([check.POINT], times):
            np.testing.assert_array_equal(field, 0.0)

    def test_reuses_integrator_without_fdtd(self):
        with patch.object(near_to_far.yee_solver, "solve", side_effect=AssertionError("FDTD used")), \
             patch.object(near_to_far.fdtd_3d, "custom_current", side_effect=AssertionError("J used")), \
             patch.object(near_to_far, "reconstruct_fields", wraps=near_to_far.reconstruct_fields) as reconstruct:
            result = check.check_error(16, 32, .01)
        self.assertEqual(reconstruct.call_count, 1)
        surface = reconstruct.call_args.args[0]
        self.assertAlmostEqual(surface["weights"].sum(), 4*np.pi*check.RADIUS**2, places=13)
        np.testing.assert_allclose(surface["weights"] @ surface["normals"], 0., atol=1e-14)
        np.testing.assert_array_equal(reconstruct.call_args.kwargs["times"], surface["times"])
        self.assertEqual(result["electric"].shape, (len(result["times"]), 3))
        self.assertLess(max(result["relative_time_l2_E"], result["relative_time_l2_H"]), .01)

    def test_angular_convergence(self):
        errors = []
        for rings in (8, 16, 32):
            result = check.check_error(rings, 2*rings, .0025)
            errors.append([result["relative_time_l2_E"], result["relative_time_l2_H"]])
        errors = np.array(errors)
        print("\nAnalytic check, angular refinement E/H:\n", errors)
        self.assertTrue(np.all(errors[1:] < .4*errors[:-1]))

    def test_time_convergence(self):
        errors = []
        for dt in (.04, .02, .01):
            result = check.check_error(32, 64, dt)
            errors.append([result["relative_time_l2_E"], result["relative_time_l2_H"]])
        errors = np.array(errors)
        print("Analytic check, time refinement E/H:\n", errors)
        self.assertTrue(np.all(errors[1:] < .4*errors[:-1]))

    def test_zero_reference_has_no_invented_denominator(self):
        with patch.object(check, "P0", (0., 0., 0.)):
            result = check.check_error(8, 16, .02)
        for label in ("E", "H"):
            np.testing.assert_array_equal(result["absolute_" + label], 0.0)
            self.assertTrue(np.isnan(result["peak_normalized_" + label]).all())
            self.assertTrue(np.isnan(result["relative_time_l2_" + label]))

    def test_rejects_invalid_observer_and_short_record(self):
        with patch.object(check, "POINT", check.CENTER):
            with self.assertRaisesRegex(ValueError, "outside"):
                check.check_error()
        with patch.object(check, "T_END", .2):
            with self.assertRaisesRegex(ValueError, "T_END"):
                check.check_error()


if __name__ == "__main__":
    unittest.main()
