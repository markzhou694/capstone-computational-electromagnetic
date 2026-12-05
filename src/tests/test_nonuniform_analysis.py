"""Small paired-domain checks, without changing saved simulation parameters."""
import contextlib
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fdtd'))
import fdtd_3d
import err_analysis as analysis


class NonuniformAnalysis(unittest.TestCase):
    def test_speed_bound_and_exterior(self):
        bounds = [(-1, 1)] * 3
        physical = np.array([[-.6, .6]] * 3)
        def epsilon(x, y, z):
            return np.where(x*x+y*y+z*z < .43**2, .25, 1.)
        def mu(x, y, z):
            return np.where(x*x+y*y+z*z < .43**2, .5, 1.)
        c = analysis.material_speed_bound(bounds, (12,)*3, epsilon, mu, physical)
        self.assertAlmostEqual(c, np.sqrt(8))
        with patch.object(analysis, 'WAVE_SPEED_BOUND', 4.):
            self.assertEqual(analysis.material_speed_bound(bounds, (12,)*3, epsilon, mu, physical), 4.)
        with self.assertRaises(ValueError):
            analysis.material_speed_bound(bounds, (12,)*3, lambda x,y,z: 1+.1*x, mu, physical)

    def test_paired_nonuniform_fields_and_norms(self):
        for eps_inside, mu_inside in [(4., 2.), (.25, .5)]:
            with self.subTest(epsilon=eps_inside, mu=mu_inside):
                def epsilon(x, y, z):
                    return np.where(x*x+y*y+z*z < .43**2, eps_inside, 1.)
                def mu(x, y, z):
                    return np.where(x*x+y*y+z*z < .43**2, mu_inside, 1.)
                settings = dict(NX=12, NY=12, NZ=12, X_RANGE=(-1.,1.),
                                Y_RANGE=(-1.,1.), Z_RANGE=(-1.,1.), PML_length=1/3,
                                CUSTOM_RADIUS=.23, CUSTOM_CENTER=(0.,0.,0.),
                                epsilon=epsilon, mu=mu, CFL=.7)
                with patch.multiple(fdtd_3d, **settings), contextlib.redirect_stdout(io.StringIO()):
                    runs = analysis.run_simulations(3.)
                small, ref = runs['pml'], runs['reference']
                np.testing.assert_allclose(small['spacing'], ref['spacing'])
                self.assertAlmostEqual(small['dt'], ref['dt'])
                self.assertAlmostEqual(small['time'], ref['time'])
                # simulation_time reserves 20 steps, including H output alignment.
                self.assertLess(runs['T_end']+20*runs['dt'], runs['t_return'])
                self.assertTrue(np.isfinite(runs['error_E']).all())
                self.assertTrue(np.isfinite(runs['error_H']).all())
                self.assertGreater(runs['peak_E'], 0)
                # Independent final-array check of the physical-domain norm.
                p = small['pml']['cells']
                q = p+ref['padding_cells']
                for key, suffix in [('electric','E'), ('magnetic','H')]:
                    diff = sum(np.sum((a[p:-p,p:-p,p:-p]-b[q:-q,q:-q,q:-q])**2)
                               for a,b in zip(small[key],ref[key]))**.5
                    self.assertAlmostEqual(diff, runs['absolute_'+suffix][-1], places=12)
                for key in ('epsilon_fields', 'mu_fields'):
                    pad = ref['padding_cells']
                    for a,b in zip(small[key],ref[key]):
                        np.testing.assert_allclose(a, b[pad:-pad,pad:-pad,pad:-pad])


if __name__ == '__main__':
    unittest.main()
