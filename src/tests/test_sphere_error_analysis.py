"""Independent sphere norms, source normalization, grid routing and convergence."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fdtd'))
import sphere_error_analysis as check
import fdtd_3d
import freq
import sphere_convergence


class SphereVerificationTests(unittest.TestCase):
    def test_observed_order_from_known_power_law(self):
        results=[]
        for n in (20,30,50,80):
            h=2/n
            result=dict(grid_n=n,h=h,dt=h/2)
            for label,power in zip(('E','H','Et','Ht'),(2,3,1.5,2.5)):
                result['relative_time_l2_'+label]=.7*h**power
            results.append(result)
        table=check.convergence_table(results)
        self.assertTrue(np.isnan(table[0,7:]).all())
        np.testing.assert_allclose(table[1:,7:],np.tile([2,3,1.5,2.5],(3,1)),rtol=1e-12)
        with self.assertRaises(ValueError):
            check.convergence_table([results[0],results[0]])

    def test_patch_area_and_tangential_constant_field(self):
        radius = .325
        previous_error = np.inf
        for n in (12,24,48):
            points, normals, weights = check.sphere_quadrature(radius,(0,0,0),n,2*n)
            np.testing.assert_allclose(np.linalg.norm(points,axis=1),radius)
            self.assertAlmostEqual(weights.sum(),4*np.pi*radius**2,places=13)
            field = np.broadcast_to([0.,0.,1.],normals.shape)
            absolute, reference = check.surface_norms(field,field,normals,weights,True)
            self.assertEqual(absolute,0)
            # Integral_S |n x z_hat|^2 dS = 8*pi*R^2/3.
            error = abs(reference**2-8*np.pi*radius**2/3)
            self.assertLess(error,previous_error/3)
            previous_error=error
            _, full = check.surface_norms(field,field,normals,weights)
            self.assertAlmostEqual(full**2,4*np.pi*radius**2,places=13)

    def test_grid_uses_current_spectrum_radius_and_does_not_mutate_example(self):
        old = (fdtd_3d.NX,fdtd_3d.NY,fdtd_3d.NZ,fdtd_3d.PML_CELLS,fdtd_3d.epsilon)
        with patch.object(check,'PHASE_TOL_DEG',12.), redirect_stdout(StringIO()):
            coarse=check.configure_grid()
        with patch.object(check,'PHASE_TOL_DEG',3.), redirect_stdout(StringIO()):
            fine=check.configure_grid()
        self.assertAlmostEqual(fine['h_limit'],coarse['h_limit']/2)
        self.assertLessEqual(fine['spacing'],fine['h_limit'])
        self.assertEqual(fine['propagation_distance'],check.RADIUS)
        self.assertEqual(old,(fdtd_3d.NX,fdtd_3d.NY,fdtd_3d.NZ,fdtd_3d.PML_CELLS,fdtd_3d.epsilon))
        t=.19
        omega=np.pi/check.PULSE_DURATION
        self.assertAlmostEqual(check.current_waveform(t),omega*(np.sin(2*omega*t)-.5*np.sin(4*omega*t)))

    def test_deposition_override_conserves_moment(self):
        center=np.array([.023,-.017,.031]); p0=np.array([2.,-1.,.5])
        h=.1; dt=.013; time=.237; duration=.8
        nodes=np.linspace(-1,1,21); mid=(nodes[:-1]+nodes[1:])/2
        before=check.dipole_moment(time-dt/2,p0,duration)[0]
        after=check.dipole_moment(time+dt/2,p0,duration)[0]
        for i,axes in enumerate(((mid,nodes,nodes),(nodes,mid,nodes),(nodes,nodes,mid))):
            xyz=np.meshgrid(*axes,indexing='ij',sparse=True)
            j=check.dipole_current(*xyz,time,h,dt,center=center,p0=p0,duration=duration)[i]
            self.assertAlmostEqual(j.sum()*h**3,(after[i]-before[i])/dt,places=10)

    def test_real_solver_refinement_reduces_all_four_errors(self):
        with patch.object(check,'PHASE_TOL_DEG',30.), \
             patch.object(check,'N_THETA',12), patch.object(check,'N_PHI',24), \
             redirect_stdout(StringIO()):
            plan=check.configure_grid()
            coarse=check.run_check(plan)
            fine=check.run_check(plan,2.)
        for label in ('E','H','Et','Ht'):
            self.assertGreater(coarse['relative_time_l2_'+label],0)
            self.assertLess(fine['relative_time_l2_'+label],.65*coarse['relative_time_l2_'+label])
            np.testing.assert_allclose(fine['peak_normalized_'+label],
                fine['absolute_'+label]/fine['reference_norm_'+label].max())
        self.assertAlmostEqual(fine['h'],coarse['h']/2)

    def test_separate_convergence_entry_without_running_solver(self):
        def fake_run(plan,refinement):
            n=check.even_grid_count(plan['cells'][0],refinement)
            result=dict(grid_n=n,h=2/n,dt=1/n)
            for label in ('E','H','Et','Ht'):
                result['relative_time_l2_'+label]=(2/n)**2
            return result
        names=('RADIUS','PHASE_TOL_DEG','INITIAL_N','N_THETA','N_PHI',
               'EPSILON','MU','BOX_HALF_WIDTH','PML_LENGTH','CFL','T_END')
        originals={name:getattr(check,name) for name in names}
        output=StringIO()
        with patch.multiple(check,**originals), \
             patch.object(check,'configure_grid',return_value={'cells':(87,)*3}), \
             patch.object(check,'run_check',side_effect=fake_run) as run, \
             patch.object(check,'save_results',return_value=[]) as save, \
             redirect_stdout(output):
            results=sphere_convergence.main()
        self.assertEqual(run.call_count,7)
        self.assertEqual([r['grid_n'] for r in results],[88,98,110,120,132,142,154])
        self.assertIn('Even grid counts (rounded up): [88, 98, 110, 120, 132, 142, 154]',output.getvalue())
        save.assert_called_once_with(results,sphere_convergence.OUTPUT_DIR)

    def test_duplicate_even_counts_rejected_before_solver(self):
        with patch.object(check,'configure_grid',return_value={'cells':(62,)*3}), \
             patch.object(sphere_convergence,'REFINEMENT_FACTORS',(1.,1.01,1.02)), \
             patch.object(check,'run_check') as run:
            with self.assertRaisesRegex(ValueError,'distinct EVEN grids'):
                sphere_convergence.main()
        run.assert_not_called()

    def test_even_grid_reaches_solver_without_running_it(self):
        # Intercept the actual solve boundary: counts, spacing and PML use even N.
        for base, factor, expected in ((62,1.5,94),(87,1.,88),(62,1.,62)):
            with patch.object(check,'timed_solve',side_effect=RuntimeError('stop before solve')) as solve, \
                 redirect_stdout(StringIO()):
                with self.assertRaisesRegex(RuntimeError,'stop before solve'):
                    check.run_check({'cells':(base,)*3},factor)
            settings=solve.call_args.kwargs
            self.assertEqual(settings['cells'],(expected,)*3)
            h=2*check.BOX_HALF_WIDTH/expected
            self.assertLessEqual(h,2*check.BOX_HALF_WIDTH/(base*factor))
            self.assertEqual(settings['pml_cells'],int(np.ceil(check.PML_LENGTH/h)))


if __name__ == '__main__':
    unittest.main()
