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


class ObserverSweepTest(unittest.TestCase):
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
