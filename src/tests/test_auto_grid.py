"""Check automatic setup, rounding and the grid actually passed to the solver."""

from contextlib import ExitStack, redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import fdtd_3d
import freq
import run_metrics
import yee_solver


class AutoGridTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        for name, value in dict(NX=8, NY=8, NZ=8, PML_CELLS=2,
                                X_RANGE=(-1., 1.), Y_RANGE=(-1., 1.), Z_RANGE=(-1., 1.),
                                epsilon=1., mu=1., T_END=.005, USE_PML=True,
                                PML_length=.4, AUTO_GRID=True).items():
            self.stack.enter_context(patch.object(fdtd_3d, name, value))
        for name, value in dict(DT=.001, END_TIME=None, ENERGY_FRACTION=.99,
                                PHASE_TOL_DEG=90., PROPAGATION_DISTANCE=.1).items():
            self.stack.enter_context(patch.object(freq, name, value))
        self.stack.enter_context(redirect_stdout(StringIO()))

    def test_rounding_pml_and_real_solver_settings(self):
        report = fdtd_3d.configure_grid()
        self.assertLessEqual(report['spacing'], report['h_limit'])
        self.assertGreaterEqual(report['cells'][0], 8)
        settings = fdtd_3d.get_simulation_settings()
        self.assertEqual(settings['cells'], report['cells'])
        self.assertEqual(settings['pml_cells'], report['pml_cells'])
        thickness = report['pml_cells'] * report['spacing']
        self.assertGreaterEqual(thickness, fdtd_3d.PML_length)
        self.assertLess(thickness, fdtd_3d.PML_length + report['spacing'])
        # A short real solve checks that this setup is accepted, including PML.
        result = yee_solver.solve(**settings)
        np.testing.assert_allclose(result['spacing'], report['spacing'])
        self.assertGreaterEqual(result['steps'], 1)
        self.assertLessEqual(result['dt'], fdtd_3d.CFL * report['spacing'] / np.sqrt(3))

    def test_slow_material_requires_more_cells(self):
        first = fdtd_3d.configure_grid()
        fdtd_3d.epsilon = lambda x, y, z: np.where(x*x+y*y+z*z < .3**2, 4., 1.)
        second = fdtd_3d.configure_grid()
        self.assertEqual((second['c_min'], second['c_max']), (.5, 1.))
        self.assertGreater(second['cells'][0], first['cells'][0])

    def test_invalid_setup_does_not_change_grid(self):
        for changes in ({'X_RANGE': (-2., 2.)}, {'current_waveform': lambda t: 0.}):
            with patch.multiple(fdtd_3d, **changes):
                with self.assertRaises(ValueError):
                    fdtd_3d.configure_grid()
            self.assertEqual((fdtd_3d.NX, fdtd_3d.NY, fdtd_3d.NZ), (8, 8, 8))
        with patch.object(freq, 'END_TIME', .5):
            with self.assertRaises(ValueError):
                fdtd_3d.configure_grid()

    def test_main_uses_selected_cells_and_manual_mode_skips_estimate(self):
        class ReachedSolver(Exception):
            pass
        for automatic in (True, False):
            fdtd_3d.AUTO_GRID = automatic
            with patch.object(fdtd_3d, 'configure_grid', wraps=fdtd_3d.configure_grid) as configure:
                with patch.object(fdtd_3d, 'timed_solve', side_effect=ReachedSolver) as solve:
                    with self.assertRaises(ReachedSolver):
                        fdtd_3d.main()
                    self.assertEqual(configure.call_count, int(automatic))
                    self.assertEqual(solve.call_args.kwargs['cells'],
                                     (fdtd_3d.NX, fdtd_3d.NY, fdtd_3d.NZ))

    def test_script_entry_uses_its_own_source_and_settings(self):
        # If freq reimports fdtd_3d, this deliberately unusable module waveform
        # would break execution. The __main__ script must pass its own callable.
        class ReachedSolver(Exception):
            pass
        with patch.object(fdtd_3d, 'current_waveform', side_effect=AssertionError('wrong source')):
            with patch.object(run_metrics, 'timed_solve', side_effect=ReachedSolver) as solve:
                with self.assertRaises(ReachedSolver):
                    runpy.run_path(fdtd_3d.__file__, run_name='__main__')
        self.assertGreaterEqual(min(solve.call_args.kwargs['cells']), 50)


if __name__ == '__main__':
    unittest.main()
