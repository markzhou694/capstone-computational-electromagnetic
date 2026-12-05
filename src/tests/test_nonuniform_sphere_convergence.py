"""Verify shared configuration and diagnostics without a production grid sweep."""
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fdtd'))
import nonuniform_sphere_convergence as study


class SharedConvergenceTests(unittest.TestCase):
    def setUp(self):
        # Mesh expectations below use a sharp sphere and a 1.25 refinement ratio.
        for setting in (patch.multiple(study.fdtd_3d, MATERIAL_SHAPE="sphere",
                                       EPSILON_SMOOTHING_SIGMA=0.0),
                        patch.object(study, "REFINEMENT_RATIO", 1.25)):
            setting.start()
            self.addCleanup(setting.stop)

    def plan(self):
        with patch.multiple(study.fdtd_3d,NX=32,NY=32,NZ=32,SPHERE_EPSILON=1.2),patch.object(study.freq,'PHASE_TOL_DEG',180):
            with patch.object(study.fdtd_3d,'configure_grid',wraps=study.fdtd_3d.configure_grid) as planner:
                result=study.configure_grid()
                planner.assert_called_once()
                self.assertFalse(planner.call_args.kwargs['apply'])
                self.assertEqual(study.fdtd_3d.NX,32)
                self.assertIs(result['settings']['epsilon'],study.fdtd_3d.epsilon)
                self.assertIs(result['settings']['current_density'],study.fdtd_3d.custom_current)
                self.assertAlmostEqual(result['c_min'],1/np.sqrt(1.2))
                return result

    def test_shared_plan_and_gentle_routing(self):
        plan=self.plan();seen=[]
        points,_,_=study.sphere_quadrature(plan['radius'],plan['center'],2,4)
        def fake_solve(**kw):
            seen.append(kw)
            nodes=[np.linspace(lo,hi,n+1) for (lo,hi),n in zip(kw['bounds'],kw['cells'])]
            x,y,z=nodes;xc,yc,zc=[(a[:-1]+a[1:])/2 for a in nodes]
            def field(axes):
                a,b,c=np.meshgrid(*axes,indexing='ij',sparse=True)
                return a+2*b+3*c
            E=tuple(field(a) for a in ((xc,y,z),(x,yc,z),(x,y,zc)))
            H=tuple(field(a) for a in ((x,yc,zc),(xc,y,zc),(xc,yc,z)))
            for n in range(0,kw['time_steps']+1,kw['frame_every']):
                kw['on_frame'](n*kw['end_time']/kw['time_steps'],E,None,H)
            return dict(dt=kw['end_time']/kw['time_steps'])
        with patch.object(study,'solve',fake_solve):
            results=[study.run_level(plan,level,points) for level in range(3)]
        for mesh,kw,result in zip(plan['meshes'],seen,results):
            self.assertEqual(kw['cells'],mesh['cells'])
            self.assertEqual(kw['time_steps'],plan['steps'])
            self.assertEqual(kw['frame_every'],1)
            h=mesh['spacing'];n=mesh['pml_cells']
            physical=kw['bounds']+np.column_stack((n*h,-n*h))
            np.testing.assert_allclose(physical,plan['physical_bounds'])
            self.assertEqual(kw['pml_cells'],mesh['pml_cells'])
            for key in ('epsilon','mu','current_density','pml_order','pml_reflection','pml_sigma_max','end_time','cfl'):
                self.assertEqual(kw[key],plan['settings'][key])
            expected=np.broadcast_to((points[:,0]+2*points[:,1]+3*points[:,2])[None,:,None],result['E'].shape)
            np.testing.assert_allclose(result['E'],expected,atol=1e-14)
            np.testing.assert_allclose(result['H'],expected,atol=1e-14)

    def test_auto_window_uses_source_extent_slowest_speed_and_tail(self):
        with patch.multiple(study, T_END="auto", TAIL_TIME=0.25):
            plan = self.plan()
        expected = (study.fdtd_3d.CUSTOM_DURATION
                    + (plan['radius'] + study.fdtd_3d.CUSTOM_RADIUS) * np.sqrt(1.2) + 0.25)
        self.assertAlmostEqual(plan['settings']['end_time'], expected)
        self.assertAlmostEqual(plan['steps'] * plan['dt'], expected)

    def test_order_with_unequal_ratios(self):
        h=np.array([1.,.81,.63])
        for p in (.5,1.,2.,3.,-1.):
            d1=abs(h[0]**p-h[1]**p);d2=abs(h[1]**p-h[2]**p)
            self.assertAlmostEqual(study.observed_order(d1,d2,h),p,places=9)
        self.assertTrue(np.isnan(study.observed_order(0,1,h)))
        with self.assertRaises(ValueError): study.observed_order(1,1,[1,1,.5])

    def test_mesh_rounding_and_no_pml(self):
        settings=dict(bounds=[(-1,1)]*3,cells=(64,)*3,pml_cells=0)
        meshes,physical=study.refinement_meshes(settings)
        self.assertEqual([m['cells'][0] for m in meshes],[64,80,100])
        for mesh in meshes: np.testing.assert_allclose(mesh['bounds'],physical)
        with patch.object(study,'REFINEMENT_RATIO',1.):
            with self.assertRaises(ValueError): study.refinement_meshes(settings)
        # PML keeps the physical region fixed and changes only its outer extent.
        settings['pml_cells']=13
        meshes,physical=study.refinement_meshes(settings)
        base_thickness=13*(2/64)
        for mesh in meshes:
            thickness=mesh['pml_cells']*mesh['spacing']
            self.assertTrue(np.all(thickness>=base_thickness-1e-14))
            self.assertTrue(np.all(thickness<base_thickness+mesh['spacing']+1e-14))
            np.testing.assert_allclose(mesh['bounds']+np.column_stack((thickness,-thickness)),physical)

    def test_sphere_clearance_and_rejection(self):
        # Reproduce the real run that previously allowed R=.3191 across r=.3.
        settings=dict(bounds=[(-1,1)]*3,cells=(136,)*3,pml_cells=28)
        meshes,physical=study.refinement_meshes(settings)
        with patch.object(study.field_extraction,'RADIUS',None):
            sphere=study.choose_sampling_sphere(physical,meshes)
        self.assertGreater(sphere['radius'],.3+np.linalg.norm(meshes[0]['spacing']))
        points=sphere['points']
        for mesh in meshes:
            nodes=[np.linspace(lo,hi,n+1) for (lo,hi),n in zip(mesh['bounds'],mesh['cells'])]
            x,y,z=nodes;xc,yc,zc=[(q[:-1]+q[1:])/2 for q in nodes]
            for axes in ((xc,y,z),(x,yc,z),(x,y,zc),(x,yc,zc),(xc,y,zc),(xc,yc,z)):
                indices=[np.searchsorted(q,points[:,j],side='right')-1 for j,q in enumerate(axes)]
                for bits in np.ndindex(2,2,2):
                    corners=np.column_stack([q[i+b] for q,i,b in zip(axes,indices,bits)])
                    self.assertTrue(np.all(np.linalg.norm(corners,axis=1)>.3))
                    self.assertTrue(np.all(corners>physical[:,0]))
                    self.assertTrue(np.all(corners<physical[:,1]))
        for bad in (.31911764705882356,.58):
            with patch.object(study.field_extraction,'RADIUS',bad):
                with self.assertRaises(ValueError): study.choose_sampling_sphere(physical,meshes)
        with patch.object(study.fdtd_3d,'SPHERE_RADIUS',.57):
            with self.assertRaises(ValueError): study.choose_sampling_sphere(physical,meshes)
        with patch.object(study.fdtd_3d,'SPHERE_CENTER',(.1,0,0)),patch.object(study.field_extraction,'RADIUS',None):
            moved=study.choose_sampling_sphere(physical,meshes)
            self.assertAlmostEqual(moved['enclosed_radius'],.4)

    def test_unreported_material_outside_sphere_is_rejected(self):
        # The geometric sphere metadata alone cannot certify arbitrary functions.
        original=study.fdtd_3d.epsilon
        def extra_material(x,y,z):
            return np.where((x-.5)**2+y*y+z*z < .04**2,2.,original(x,y,z))
        with patch.object(study.fdtd_3d,'epsilon',extra_material):
            with self.assertRaisesRegex(ValueError,'collar/exterior'):
                self.plan()

    def test_known_order_and_output(self):
        plan=self.plan()
        def fake_level(plan,level,points):
            times=np.arange(plan['steps']+1)*plan['dt'];mesh=plan['meshes'][level];spacing=mesh['spacing']
            field=np.sin(times[:,None,None])*np.ones((1,len(points),3))*(1+spacing[0]**2)
            return dict(times=times,E=field,H=2*field,cells=np.array(mesh['cells']),bounds=mesh['bounds'],
                        spacing=spacing,dt=plan['dt'],steps=plan['steps'],
                        pml_cells=mesh['pml_cells'])
        with tempfile.TemporaryDirectory() as tmp,patch.object(study,'OUTPUT_DIR',Path(tmp)),patch.object(study,'configure_grid',return_value=plan),patch.object(study,'run_level',fake_level):
            _,table=study.main()
            self.assertEqual(table.shape, (4,4))
            h0,h1,h=[m['spacing'][0] for m in plan['meshes']]
            np.testing.assert_allclose(table[:,2]/table[:,3],(h0*h0-h1*h1)/(h1*h1-h*h),atol=1e-10)
            self.assertEqual(len(list(Path(tmp).glob('sphere_*.npz'))),3)
            mesh_names = [study.mesh_name(mesh['cells']) for mesh in plan['meshes'][-2:]]
            self.assertEqual({p.stem for p in Path(tmp).glob('*.pdf')},
                             {'sphere_difference', 'sphere_order', 'convergence_comparison',
                              'tangential_map_' + '_'.join(mesh_names)})
            with np.load(next(Path(tmp).glob('sphere_*.npz')),allow_pickle=False) as data:
                self.assertIn('grid_config_cutoff',data)
                self.assertIn('physical_bounds',data)


if __name__=='__main__':unittest.main()
