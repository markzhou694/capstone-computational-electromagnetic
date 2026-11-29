"""Independent analytic and convergence checks for time-domain spherical modes."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"fdtd"))
import spherical_dipole_check as check
from analytic_dipole_check import dipole_fields


def exact_surface(dt=.005, epsilon=1.0, mu=1.0):
    """Gauss-Legendre sphere: independent quadrature isolates temporal error."""
    z, w = np.polynomial.legendre.leggauss(8)
    phi = np.arange(16)*2*np.pi/16
    z, phi = np.meshgrid(z, phi, indexing="ij")
    normals = np.column_stack(((np.sqrt(1-z*z)*np.cos(phi)).ravel(),
                               (np.sqrt(1-z*z)*np.sin(phi)).ravel(), z.ravel()))
    center = np.array([.02, -.03, .01])
    radius = .325
    c = 1/np.sqrt(epsilon*mu)
    times = np.arange(int(np.ceil((1+radius/c+.4)/dt))+1)*dt
    settings = dict(epsilon=epsilon, mu=mu, center=center,
                    p0=(.8, -.3, .5), duration=1.0)
    electric, magnetic = dipole_fields(center+radius*normals, times, **settings)
    surface = dict(times=times, center=center, radius=radius, normals=normals,
                   weights=np.repeat(radius**2*w*2*np.pi/16, 16),
                   electric=electric, magnetic=magnetic, epsilon=epsilon, mu=mu)
    return surface, settings


def relative_error(numerical, exact):
    return np.linalg.norm(numerical-exact)/np.linalg.norm(exact)


class SphericalDipoleCheck(unittest.TestCase):
    def test_vector_harmonics_are_orthonormal_and_tangent(self):
        surface, _ = exact_surface()
        normals = surface["normals"]
        weights = surface["weights"]/surface["radius"]**2
        scalar, tangent = [], []
        for l in range(1, 4):
            for m in range(-l, l+1):
                Y, Psi, Phi = check.vector_harmonic(normals, l, m)
                scalar.append(Y)
                tangent.extend((Psi, Phi))
                np.testing.assert_allclose(np.sum(normals*Psi, axis=1), 0, atol=2e-15)
                np.testing.assert_allclose(np.sum(normals*Phi, axis=1), 0, atol=2e-15)
        scalar, tangent = np.array(scalar), np.array(tangent)
        scalar_gram = (scalar*weights) @ scalar.T
        vector_gram = np.einsum('aqj,bqj,q->ab', tangent, tangent, weights)
        np.testing.assert_allclose(scalar_gram, np.eye(len(scalar)), atol=5e-14)
        np.testing.assert_allclose(vector_gram, np.eye(len(tangent)), atol=5e-14)

    def test_nonunit_medium_both_polarizations_and_pole_observers(self):
        surface, settings = exact_surface(epsilon=2.25, mu=1.44)
        impedance = np.sqrt(surface["mu"]/surface["epsilon"])
        for magnetic_dipole in (False, True):
            data = dict(surface)
            if magnetic_dipole:
                # Maxwell duality generates an independent TE test from the TM dipole.
                data["electric"] = impedance*surface["magnetic"]
                data["magnetic"] = -surface["electric"]/impedance
            modes = check.project_surface(data, 1)
            for offset in ((.0, .0, .5), (.0, .0, -2.0), (2., -.4, .6)):
                point = surface["center"]+offset
                # The propagation stage cannot consult the analytic source/reference.
                with patch.object(check, "dipole_fields", side_effect=AssertionError("Reference used")):
                    result = check.reconstruct_fields(modes, point)
                E, H = dipole_fields([point], result["times"], **settings)
                E, H = E[:, 0], H[:, 0]
                if magnetic_dipole:
                    E, H = impedance*H, -E/impedance
                self.assertLess(relative_error(result["electric"], E), .001)
                self.assertLess(relative_error(result["magnetic"], H), .001)

    def test_second_order_time_refinement(self):
        errors = []
        for dt in (.02, .01, .005):
            surface, settings = exact_surface(dt)
            point = surface["center"]+np.array([.45, .1, .05])
            result = check.reconstruct_fields(check.project_surface(surface, 1), point)
            exact_E, exact_H = dipole_fields([point], result["times"], **settings)
            errors.append([relative_error(result["electric"], exact_E[:, 0]),
                           relative_error(result["magnetic"], exact_H[:, 0])])
        errors = np.array(errors)
        self.assertTrue(np.all(errors[:-1]/errors[1:] > 3.7), errors)

    def test_existing_latitude_quadrature_refines(self):
        coarse = check.check_error(1, 8, 16, .00125)
        fine = check.check_error(1, 16, 32, .00125)
        for label in ("E", "H"):
            key = "relative_time_l2_"+label
            self.assertLess(fine[key], coarse[key]/3.5)

    def test_displaced_dipole_needs_and_converges_with_higher_modes(self):
        errors = []
        with patch.object(check, "SOURCE_OFFSET", (.08, -.04, .02)):
            for degree in (1, 2, 4, 6):
                result = check.check_error(degree, 32, 64, .0025)
                errors.append([result["relative_time_l2_E"], result["relative_time_l2_H"]])
        errors = np.array(errors)
        self.assertTrue(np.all(np.diff(errors, axis=0) < 0), errors)
        self.assertTrue(np.all(errors[0] > .3), errors)
        self.assertTrue(np.all(errors[-1] < .002), errors)

    def test_delayed_coverage_zero_history_and_invalid_inputs(self):
        surface, _ = exact_surface()
        modes = check.project_surface(surface, 1)
        point = surface["center"]+np.array([1., 0., 0.])
        delay = 1-surface["radius"]  # c=1.
        before = check.reconstruct_fields(modes, point, times=[0., delay/2])
        np.testing.assert_array_equal(before["electric"], 0)
        np.testing.assert_array_equal(before["magnetic"], 0)
        with self.assertRaisesRegex(ValueError, "coverage"):
            check.reconstruct_fields(modes, point, times=[surface["times"][-1]+delay+.01])
        with self.assertRaisesRegex(ValueError, "outside"):
            check.reconstruct_fields(modes, surface["center"])
        shifted = dict(surface, times=surface["times"]+.01)
        with self.assertRaisesRegex(ValueError, "starting at zero"):
            check.project_surface(shifted, 1)
        zero = dict(surface, electric=np.zeros_like(surface["electric"]),
                    magnetic=np.zeros_like(surface["magnetic"]))
        result = check.reconstruct_fields(check.project_surface(zero, 3), point)
        np.testing.assert_array_equal(result["electric"], 0)
        np.testing.assert_array_equal(result["magnetic"], 0)
        with patch.object(check, "P0", (0., 0., 0.)):
            comparison = check.check_error(1, 4, 8, .01)
        self.assertTrue(np.isnan(comparison["relative_time_l2_E"]))
        self.assertTrue(np.isnan(comparison["peak_normalized_H"]).all())


if __name__ == "__main__":
    unittest.main()
