"""Verify FDTD fields ON a sphere against a homogeneous-medium exact dipole.

Use sphere_convergence.py as the short, editable convergence entry point.
This independent benchmark is not the dielectric sphere/custom_current experiment.
The same fdtd_3d.configure_grid selects h from the benchmark's CURRENT spectrum
and delta-phi tolerance. No boundary integral or exterior reconstruction runs.
See src/README.md, "Sphere-field verification", for the problem/error formulas.
"""

from pathlib import Path
import numpy as np
import fdtd_3d
import freq
from analytic_dipole_check import dipole_moment, dipole_fields
from fdtd_dipole_check import dipole_current
from field_extraction import trilinear
from run_metrics import timed_solve
from figure_style import scientific_plot, save_figure, COLORS, FIELD_LABELS


# ===== Editable benchmark settings (normalized length/time units) =====
EPSILON = 1.0                 # Uniform scalar medium, required by this exact solution.
MU = 1.0
BOX_HALF_WIDTH = 1.0
PML_LENGTH = 0.4
PML_ORDER = 3
PML_REFLECTION = 1e-12
CFL = fdtd_3d.CFL
CENTER = (0.0, 0.0, 0.0)     # Both dipole and sampling-sphere center.
P0 = (1.0, -1.0, 1.0)        # Dipole moment vector, not current density.
PULSE_DURATION = 1.0
T_END = 2.0                   # Must cover PULSE_DURATION + RADIUS/c.
RADIUS = 0.325                # L=RADIUS automatically in the phase estimate.
PHASE_TOL_DEG = None          # None reads freq.PHASE_TOL_DEG at call time.
INITIAL_N = 24                # Minimum/initial material-sampling grid, not final N.
N_THETA, N_PHI = 24, 48       # Quadrature counts, independent of FDTD cell count.
REFINEMENT_FACTORS = (1.0, 1.125, 1.25, 1.375, 1.5, 1.625, 1.75)
# Seven grids from N_auto to ceil(1.75*N_auto); use (1.0,) for one quick check.


def current_waveform(t):
    """Scalar g(t)=d/dt sin(pi*t/T)^4: J=P0*g(t)*delta(x-CENTER).

    For 0<t<T, g=(pi/T)*(sin(2*pi*t/T)-sin(4*pi*t/T)/2); zero otherwise.
    FFT this rate, not the moment itself or fdtd_3d.custom_current's waveform.
    """
    return float(dipole_moment(t, (1., 0., 0.), PULSE_DURATION)[1][0])


def configure_grid():
    """Return the shared phase-based grid plan without changing fdtd_3d globals.

    Spectrum: integral_0^fmax |g_hat|^2 / integral_0^Nyquist |g_hat|^2 >= eta.
    lambda_min=c_min/fmax; S=CFL*c_min/(sqrt(3)*c_max); L=RADIUS.
    h_limit=lambda_min*sqrt(3*delta_phi_tol*lambda_min/(pi^3*(1-S^2)*L)),
    where delta_phi_tol is in radians. N=ceil(2*A/h_limit), at least INITIAL_N.
    Actual h=2*A/N. This is a dispersion design estimate, not a total-error bound.
    """
    if (np.ndim(EPSILON) or np.ndim(MU) or not np.isfinite([EPSILON, MU]).all()
            or min(EPSILON, MU) <= 0):
        raise ValueError("This analytic benchmark requires positive uniform scalar epsilon and mu.")
    if not np.isfinite(PULSE_DURATION) or PULSE_DURATION <= 0:
        raise ValueError("PULSE_DURATION must be positive and finite.")
    settings = dict(bounds=[(-BOX_HALF_WIDTH, BOX_HALF_WIDTH)]*3,
                    cells=(INITIAL_N,)*3, epsilon=EPSILON, mu=MU,
                    cfl=CFL, end_time=T_END, pml_cells=1)  # PML enabled; count recalculated.
    print("Sphere benchmark: homogeneous dipole; FFT of p_dot(t), L=RADIUS.")
    return fdtd_3d.configure_grid(
        settings, waveform_function=current_waveform, pulse_duration=PULSE_DURATION,
        phase_tol_deg=PHASE_TOL_DEG, propagation_distance=RADIUS,
        pml_length=PML_LENGTH, apply=False,
    )


def sphere_quadrature(radius, center, n_theta, n_phi):
    """Return points/normals (Q,3), area weights (Q,), Q=n_theta*n_phi.

    theta_i=(i+1/2)*pi/Ntheta; phi_j=2*pi*j/Nphi; no poles or duplicate seam.
    w_ij=R^2*Delta_phi*(cos(theta_i-Delta_theta/2)-cos(theta_i+Delta_theta/2)).
    Each weight is the exact patch area; its field value uses midpoint sampling.
    """
    if (not np.isfinite(radius) or radius <= 0 or len(center) != 3
            or not np.isfinite(center).all()):
        raise ValueError("Require positive radius and finite center of length 3.")
    if any(not isinstance(n, (int, np.integer)) for n in (n_theta, n_phi)) or n_theta < 2 or n_phi < 4:
        raise ValueError("Require integer N_THETA>=2 and N_PHI>=4.")
    theta = (np.arange(n_theta)+.5)*np.pi/n_theta
    phi = np.arange(n_phi)*2*np.pi/n_phi
    theta, phi = np.meshgrid(theta, phi, indexing='ij')
    normals = np.column_stack(((np.sin(theta)*np.cos(phi)).ravel(),
                              (np.sin(theta)*np.sin(phi)).ravel(), np.cos(theta).ravel()))
    edges = np.linspace(0, np.pi, n_theta+1)
    weights = np.repeat(radius**2*(2*np.pi/n_phi)*(np.cos(edges[:-1])-np.cos(edges[1:])), n_phi)
    return np.asarray(center)+radius*normals, normals, weights


def surface_norms(values, exact, normals, weights, tangential=False):
    """Area-weighted L2 difference/reference norms for vectors (Q,3).

    Tangential case uses n x F; its norm equals that of F-(n.F)n.
    Compare signed vectors before taking norms, preserving phase/direction error.
    """
    if tangential:
        values = np.cross(normals, values)
        exact = np.cross(normals, exact)
    difference = np.sqrt(np.sum(weights[:, None]*(values-exact)**2))
    reference = np.sqrt(np.sum(weights[:, None]*exact**2))
    return difference, reference


def even_grid_count(base_count, refinement=1.0):
    """Round N0*refinement UP to an even N, preserving centered-source alignment."""
    if not np.isfinite(refinement) or refinement < 1:
        raise ValueError("refinement must be finite and >=1.")
    return 2*int(np.ceil(base_count*refinement/2))


def run_check(plan=None, refinement=1.0):
    """Solve once; return scalar norm histories and grid/source metadata.

    N=2*ceil(N0*refinement/2) keeps every grid even and never coarsens the plan.
    Exact fields are evaluated only in the callback.
    Retains no full volume/surface time history. Includes deposition, stepping,
    PML and trilinear extraction errors. H is already time-aligned by the solver.
    """
    plan = configure_grid() if plan is None else plan
    count = even_grid_count(plan['cells'][0], refinement)
    h = 2*BOX_HALF_WIDTH/count
    c = 1/np.sqrt(EPSILON*MU)
    pml_cells = fdtd_3d.pml_length_to_cells(PML_LENGTH, [(-BOX_HALF_WIDTH, BOX_HALF_WIDTH)]*3, (count,)*3)
    physical_half_width = BOX_HALF_WIDTH-pml_cells*h
    points, normals, weights = sphere_quadrature(RADIUS, CENTER, N_THETA, N_PHI)
    if RADIUS <= 2*np.sqrt(3)*h or np.max(np.abs(CENTER))+RADIUS+np.sqrt(3)*h >= physical_half_width:
        raise ValueError("Sphere/interpolation stencil must clear deposited source and PML; refine or enlarge box.")
    if not np.isfinite(T_END) or T_END < PULSE_DURATION+RADIUS/c:
        raise ValueError("T_END must include the entire exact sphere pulse: duration+RADIUS/c.")
    if np.asarray(P0).shape != (3,) or not np.isfinite(P0).all() or np.linalg.norm(P0) == 0:
        raise ValueError("P0 must be a finite nonzero moment vector of length 3.")
    steps = int(np.ceil(T_END/(CFL*h/(c*np.sqrt(3)))))
    dt = T_END/steps  # Same dt in the source time average AND solver.
    nodes = np.linspace(-BOX_HALF_WIDTH, BOX_HALF_WIDTH, count+1)
    centers = (nodes[:-1]+nodes[1:])/2
    e_axes = ((centers,nodes,nodes),(nodes,centers,nodes),(nodes,nodes,centers))
    h_axes = ((nodes,centers,centers),(centers,nodes,centers),(centers,centers,nodes))
    histories = {'times': []}
    for label in ('E', 'H', 'Et', 'Ht'):
        histories['absolute_'+label] = []
        histories['reference_norm_'+label] = []

    def record(time, electric, unused_centers, magnetic):
        histories['times'].append(time)
        exact_E, exact_H = dipole_fields(points, [time], epsilon=EPSILON, mu=MU,
                                        center=CENTER, p0=P0, duration=PULSE_DURATION)
        for label, fields, axes, exact in (('E',electric,e_axes,exact_E[0]),
                                            ('H',magnetic,h_axes,exact_H[0])):
            values = np.column_stack([trilinear(field, axis, points) for field, axis in zip(fields, axes)])
            for tangential in (False, True):
                key = label+'t' if tangential else label
                difference, reference = surface_norms(values, exact, normals, weights, tangential)
                histories['absolute_'+key].append(difference)
                histories['reference_norm_'+key].append(reference)

    def current(x, y, z, time):
        return dipole_current(x, y, z, time, h, dt, center=CENTER, p0=P0, duration=PULSE_DURATION)

    print(f"Sphere check: N={count}, h={h:.8g}, dt={dt:.8g}, steps={steps}, samples={len(weights)}")
    solution = timed_solve('Sphere FDTD', bounds=[(-BOX_HALF_WIDTH,BOX_HALF_WIDTH)]*3,
                           cells=(count,)*3, end_time=T_END, time_steps=steps, cfl=CFL,
                           epsilon=EPSILON, mu=MU, current_density=current,
                           pml_cells=pml_cells, pml_order=PML_ORDER, pml_reflection=PML_REFLECTION,
                           on_frame=record, frame_every=1)
    result = {name: np.asarray(value) for name, value in histories.items()}
    for label in ('E','H','Et','Ht'):
        difference, reference = result['absolute_'+label], result['reference_norm_'+label]
        peak = reference.max()
        # Fixed peak denominator, NOT the instantaneous norm near a zero crossing.
        result['peak_normalized_'+label] = difference/peak if peak > 0 else np.full_like(difference,np.nan)
        intervals = np.diff(result['times'])
        denominator = np.sum(.5*(reference[:-1]**2+reference[1:]**2)*intervals)
        numerator = np.sum(.5*(difference[:-1]**2+difference[1:]**2)*intervals)
        result['relative_time_l2_'+label] = np.sqrt(numerator/denominator) if denominator > 0 else np.nan
    result.update(grid_n=count, h=h, dt=solution['dt'], steps=steps, radius=RADIUS,
                  center=np.asarray(CENTER), p0=np.asarray(P0), epsilon=EPSILON, mu=MU,
                  pulse_duration=PULSE_DURATION, end_time=T_END, cfl=CFL,
                  n_theta=N_THETA, n_phi=N_PHI, pml_cells=pml_cells, pml_length=pml_cells*h,
                  box_half_width=BOX_HALF_WIDTH, pml_reflection=PML_REFLECTION, pml_order=PML_ORDER,
                  cutoff=plan['cutoff'], energy_fraction=freq.ENERGY_FRACTION,
                  phase_tol_deg=plan['phase_tol_deg'], h_limit=plan['h_limit'],
                  wall_seconds=solution['performance']['wall_seconds'])
    return result


def convergence_table(results):
    """Return rows [N,h,dt,e_E,e_H,e_Et,e_Ht,p_E,p_H,p_Et,p_Ht].

    e is relative space-time L2 error; adjacent observed order is
    p=log(e_previous/e_current)/log(h_previous/h_current).
    The first row and zero-error pairs have undefined order (NaN).
    Require distinct, successively finer grids; p is measured, not assumed.
    """
    table = np.full((len(results), 11), np.nan)
    for i, result in enumerate(results):
        table[i, :3] = result['grid_n'], result['h'], result['dt']
        table[i, 3:7] = [result['relative_time_l2_'+label] for label in ('E','H','Et','Ht')]
        if i:
            if not table[i, 1] < table[i-1, 1]:
                raise ValueError('Convergence requires distinct grids with decreasing h.')
            for j in range(4):
                previous, current = table[i-1, 3+j], table[i, 3+j]
                if previous > 0 and current > 0:
                    table[i, 7+j] = np.log(previous/current)/np.log(table[i-1, 1]/table[i, 1])
    return table


def save_results(results, output_dir):
    """Save norm histories as NPZ/CSV, a four-panel error PNG, and convergence if available."""
    import matplotlib.pyplot as plt
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    table = convergence_table(results)
    path = output_dir/'sphere_convergence.csv'
    np.savetxt(path, table, delimiter=',',
               header='N,h,dt,error_E,error_H,error_Et,error_Ht,order_E,order_H,order_Et,order_Ht', comments='')
    paths.append(path)
    for result in results:
        stem = output_dir/f"sphere_N{result['grid_n']}"
        np.savez(stem.with_suffix('.npz'), **result)
        keys = ['times']+[prefix+label for label in ('E','H','Et','Ht')
                          for prefix in ('absolute_','reference_norm_','peak_normalized_')]
        np.savetxt(stem.with_suffix('.csv'), np.column_stack([result[k] for k in keys]),
                   delimiter=',', header=','.join(keys), comments='')
        paths.extend([stem.with_suffix('.npz'), stem.with_suffix('.csv')])
    paths.extend(save_plots(results, output_dir))
    return paths


@scientific_plot
def save_plots(results, output_dir):
    """Render saved sphere results without running a solver or rewriting data.

    Display error fractions as percent; logarithmic convergence axes retain h.
    Slopes are least-squares fits of log(error) vs log(h), not forced to two.
    """
    import matplotlib.pyplot as plt
    from matplotlib.ticker import LogLocator, NullFormatter, FuncFormatter, FixedLocator
    paths = []
    labels = ('E','H','Et','Ht')
    colors = plt.colormaps['Blues'](np.linspace(.45,.95,len(results)))
    line_styles = ('-', '--', '-.', ':')
    fig, axes = plt.subplots(2,2,figsize=(11.5,7.5),sharex=True,layout='constrained')
    for panel,(ax,label,math_label) in enumerate(zip(axes.flat,labels,FIELD_LABELS)):
        for i,result in enumerate(results):
            ax.plot(result['times'],100*result['peak_normalized_'+label],
                    color=colors[i],linestyle=line_styles[i%4],label=rf"$N = {int(result['grid_n'])}$")
        ax.set_title(f"({chr(97+panel)})  {math_label}",loc='left')
        ax.set_ylabel('Peak-normalized error (%)')
        ax.set_ylim(bottom=0)
        ax.grid(axis='y')
        if panel>=2: ax.set_xlabel('Time $t$ (solver units)')
    handles,names=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,names,loc='outside lower center',ncol=min(4,len(results)))
    fig.suptitle(rf"Sphere-field verification   |   $R = {float(results[0]['radius']):g}$")
    paths.extend(save_figure(fig,Path(output_dir)/'sphere_error.png', material=results[0]))
    plt.close(fig)
    if len(results)>1:
        h = np.array([float(r['h']) for r in results])
        fig, ax = plt.subplots(figsize=(9.6,6),layout='constrained')
        for label,name,color,marker,style in zip(labels,FIELD_LABELS,COLORS,('o','s','^','D'),line_styles):
            errors=np.array([float(r['relative_time_l2_'+label]) for r in results])
            valid=(errors>0)&np.isfinite(errors)&(h>0)
            legend=name
            if np.count_nonzero(valid)>=2:
                order=np.polyfit(np.log(h[valid]),np.log(errors[valid]),1)[0]
                legend+=rf'  ($p = {order:.2f}$)'
            ax.loglog(h,100*errors,color=color,marker=marker,linestyle=style,
                      markerfacecolor='white',markeredgewidth=1.5,label=legend)
        scale=float(results[0]['relative_time_l2_E'])
        ax.loglog(h,100*scale*(h/h[0])**2,color='#505B66',linestyle=(0,(5,3)),
                  linewidth=1.5,label=r'$O(h^2)$ reference',zorder=1)
        ax.set(xlabel=r'Grid spacing $h$ (solver units)',
               ylabel=r'Relative space–time $L^2$ error (%)',title='Sphere-field convergence')
        ax.xaxis.set_major_locator(FixedLocator(h))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value,pos:f'{value:.4f}'))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_locator(LogLocator(base=10,subs=(1,2,3,4,5,6,8)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value,pos:f'{value:g}'))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.grid(which='major')
        ax.legend(loc='upper left')
        paths.extend(save_figure(fig,Path(output_dir)/'sphere_convergence.png', material=results[0]))
        plt.close(fig)
    return paths


def main(output_dir=None):
    """Configure from phase tolerance, solve each requested refinement, save evidence."""
    plan = configure_grid()
    results = []
    for factor in REFINEMENT_FACTORS:
        result = run_check(plan, factor)
        results.append(result)
        for label in ('E','H','Et','Ht'):
            print(f"N={result['grid_n']} {label}: relative time-L2={result['relative_time_l2_'+label]:.6%}; "
                  f"peak error={np.max(result['peak_normalized_'+label]):.6%}")
        if len(results)>1:
            order = convergence_table(results)[-1, 7:]
            print('Adjacent observed orders [E,H,Et,Ht]:', np.array2string(order, precision=3))
    output_dir = Path(__file__).resolve().parents[1]/'outputs'/'sphere_verification' if output_dir is None else output_dir
    for path in save_results(results, output_dir):
        print(f"Saved: {path}")
    return results


if __name__ == '__main__':
    main()
