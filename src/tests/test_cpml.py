"""CPML recurrence, Yee alignment, boundary metadata and matched-domain reflection."""

from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"fdtd"))
import cpml
import yee_solver as yee
from field_extraction import trilinear
from fdtd_dipole_check import validate_surface_boundaries


def pulse_current(x, y, z, t):
    """Compact smooth spatial bump times the derivative of a sin^4 pulse."""
    r2 = x*x+y*y+z*z
    spatial = np.maximum(1-r2/.16**2, 0.)**3
    duration = .5
    if 0 < t < duration:
        phase = np.pi*t/duration
        rate = np.pi/duration*(np.sin(2*phase)-.5*np.sin(4*phase))
    else:
        rate = 0.
    return spatial*rate, -.5*spatial*rate, .25*spatial*rate


def reflection_comparison():
    """Compare identical probes, source grids and dt; only the outer boundary differs.

    The reference has no absorber and its PEC reflection cannot return to
    any probe before the final time. Every probe is inside the small run's
    physical interior. Peak error is normalized by the reference peak.
    """
    probes = np.array(((.25, .1, .05), (-.2, .3, .1), (.05, -.2, .3)))
    runs = {}
    for method in ("reference", "pec", "pml", "cpml"):
        half_width, count = (2.25, 90) if method == "reference" else (1., 40)
        bounds = [(-half_width, half_width)]*3
        nodes = np.linspace(-half_width, half_width, count+1)
        centers = (nodes[:-1]+nodes[1:])/2
        axes = ((centers,nodes,nodes),(nodes,centers,nodes),(nodes,nodes,centers))
        history = []

        def record(t, electric, unused, magnetic):
            history.append(np.column_stack([trilinear(values, axis, probes)
                                            for values, axis in zip(electric, axes)]))

        result = yee.solve(bounds, (count,)*3, 2.5, cfl=.7, time_steps=140,
                           current_density=pulse_current, on_frame=record,
                           pml_cells=8 if method in ("pml", "cpml") else 0,
                           pml_type=method if method in ("pml", "cpml") else "cpml",
                           pml_reflection=1e-8)
        runs[method] = np.asarray(history)
        if method == "cpml":
            runs["memory_values"] = result["pml"]["memory_values"]
    reference = runs["reference"]
    peak = np.linalg.norm(reference.reshape(len(reference), -1), axis=1).max()
    errors = {}
    for method in ("pec", "pml", "cpml"):
        difference = (runs[method]-reference).reshape(len(reference), -1)
        errors[method] = float(np.linalg.norm(difference, axis=1).max()/peak)
    return errors, runs


class CPMLTests(unittest.TestCase):
    def test_constant_derivative_matches_exact_convolution(self):
        nodes = np.linspace(-1, 1, 13)
        centers = (nodes[:-1]+nodes[1:])/2
        coordinates = (np.meshgrid(nodes,centers,centers,indexing="ij",sparse=True),
                       np.meshgrid(centers,nodes,centers,indexing="ij",sparse=True),
                       np.meshgrid(centers,centers,nodes,indexing="ij",sparse=True))
        physical = np.array([[-.5,.5]]*3)
        dt, epsilon, kappa_max, alpha_max = .01, 2., 3., .4
        state = cpml.make_memory(coordinates, physical, np.array([.5]*3),
                                 np.array([4.]*3), 3, epsilon, dt, kappa_max, alpha_max)
        item = state[0][0]  # d_y(E_z), at H_x's y half points.
        fraction = np.maximum(np.abs(centers)-.5,0)/.5
        sigma = 4*fraction**3
        kappa = 1+2*fraction**3
        alpha = alpha_max*(1-fraction)
        rate = (sigma/kappa+alpha)/epsilon
        steady = -sigma/(kappa*(sigma+kappa*alpha))
        for step in range(1,8):
            derivative = np.ones((13,12,12))
            filtered = cpml.filter_derivative(derivative, item)
            expected = 1/kappa + steady*(1-np.exp(-rate*step*dt))
            np.testing.assert_allclose(filtered, np.broadcast_to(expected[None,:,None],filtered.shape),
                                       rtol=1e-13,atol=1e-14)
        old_memory = item["psi"].copy()
        cpml.filter_derivative(np.ones((13,12,12)),item,update_memory=False)
        np.testing.assert_array_equal(item["psi"],old_memory)
        self.assertLess(sum(m["psi"].size for component in state for m in component),
                        2*sum(np.prod(np.broadcast_shapes(*(q.shape for q in xyz))) for xyz in coordinates))

    def test_default_and_output_callbacks_do_not_change_evolution(self):
        settings = dict(bounds=[(-.5,.5)]*3,cells=(14,16,18),end_time=1.5,
                        pml_cells=3,current_density=pulse_current,cpml_kappa_max=2.5,
                        cpml_alpha_max=.2)
        traces = []
        dense = yee.solve(**settings,on_frame=lambda t,e,c,h: traces.append(t),frame_every=1)
        sparse = yee.solve(**settings,on_frame=lambda *args: None,frame_every=13)
        self.assertEqual(dense["pml"]["type"],"cpml")
        for key in ("electric","magnetic"):
            for a,b in zip(dense[key],sparse[key]):
                np.testing.assert_array_equal(a,b)
        self.assertEqual(traces[0],0.)
        self.assertEqual(traces[-1],1.5)
        self.assertTrue(all(np.isfinite(a).all() for a in dense["electric"]+dense["magnetic"]))

    def test_lossless_cpml_matches_pec_and_validation(self):
        settings = dict(bounds=[(-1,1)]*3,cells=(12,14,16),end_time=.7,
                        current_density=pulse_current)
        plain = yee.solve(**settings)
        for method in ("pml","cpml"):
            result = yee.solve(**settings,pml_cells=2,pml_type=method,pml_sigma_max=0.)
            for key in ("electric","magnetic"):
                for a,b in zip(plain[key],result[key]):
                    np.testing.assert_allclose(a,b,rtol=1e-13,atol=1e-14)
        for kwargs in (dict(pml_type="bad"),dict(cpml_kappa_max=.9),
                       dict(cpml_alpha_max=-1),dict(cpml_alpha_max=np.nan)):
            with self.assertRaises(ValueError):
                yee.solve(**settings,pml_cells=2,**kwargs)

    def test_matched_material_and_time_scaling(self):
        settings = dict(bounds=[(-.5,.5)]*3,cells=(14,16,18),pml_cells=3,
                        cpml_kappa_max=2.5,cpml_alpha_max=.2)
        original = yee.solve(**settings,end_time=1.5,current_density=pulse_current)
        scaled = yee.solve(**settings,end_time=6.,epsilon=4.,mu=4.,
                           current_density=lambda x,y,z,t: pulse_current(x,y,z,t/4))
        self.assertEqual(original['steps'],scaled['steps'])
        for key in ('electric','magnetic'):
            for a,b in zip(original[key],scaled[key]):
                np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-14)

    def test_gauss_laws_in_the_physical_interior(self):
        p = 4
        solution = yee.solve([(-1,1)]*3,(20,22,24),1.8,pml_cells=p,
                             current_density=pulse_current,
                             epsilon=lambda x,y,z: np.where(x*x+y*y+z*z < .2**2,2.,1.),
                             cpml_kappa_max=2.,cpml_alpha_max=.15)
        d = tuple(eps*e for eps,e in zip(solution['epsilon_fields'],solution['electric']))
        div_d = yee.divergence_e(d,solution['spacing'])
        interior = (slice(p,-p),)*3  # All divergence-stencil samples are outside the absorber.
        np.testing.assert_allclose(div_d[interior],solution['charge'][interior],atol=1e-12)
        bx,by,bz = (mu*h for mu,h in zip(solution['mu_fields'],solution['magnetic']))
        dx,dy,dz = solution['spacing']
        div_b = np.diff(bx,axis=0)/dx+np.diff(by,axis=1)/dy+np.diff(bz,axis=2)/dz
        np.testing.assert_allclose(div_b[interior],0,atol=1e-12)

    def test_mixed_old_pml_and_cpml_archives_are_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            old,new=Path(d)/"old.npz",Path(d)/"new.npz"
            np.savez(old,pml_length=.4)  # Original archives have no boundary-method tag.
            np.savez(new,pml_length=.4,pml_type="cpml",cpml_kappa_max=1.,cpml_alpha_max=.05)
            validate_surface_boundaries([old,old])
            validate_surface_boundaries([new,new])
            with self.assertRaisesRegex(ValueError,"different absorbers"):
                validate_surface_boundaries([old,new])

    def test_reflection_against_larger_domain(self):
        errors,_ = reflection_comparison()
        print("\nMatched-domain peak errors:",errors)
        self.assertLess(errors["cpml"],.01)
        self.assertLess(errors["cpml"],errors["pec"]/20)
        self.assertLess(errors["pml"],.01)


if __name__ == "__main__":
    unittest.main()
