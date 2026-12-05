"""Sphere self-convergence for the ACTUAL fdtd_3d problem: three gently refined grids.

Material/source/box/CFL/time/PML settings come from fdtd_3d at call time.
The base mesh comes from fdtd_3d.configure_grid (freq.py phase/spectrum settings).
This entry explicitly requests automatic sizing, even if AUTO_GRID is False.
No dipole source, analytic solution or independent material model is substituted.
Run this file; physical parameters belong in fdtd_3d.py, phase tolerance in freq.py.
Use --exterior to compare the reconstructed E/H at three observers instead.
Optional --sigma sets fdtd_3d's Gaussian width in physical length units for this run.
"""
from pathlib import Path
from time import perf_counter
from importlib import import_module
import numpy as np
import fdtd_3d
import freq
import field_extraction
from yee_solver import solve
from field_extraction import trilinear
from sphere_error_analysis import sphere_quadrature
from figure_style import scientific_plot, save_figure, COLORS, FIELD_LABELS, material_label, boundary_label

REFINEMENT_RATIO = 1.05  # Targets: 1, r, r**2; actual spacings account for even rounding.

OUTPUT_DIR = Path(__file__).resolve().parents[1]/'outputs'/'nonuniform_sphere_convergence'
LABELS = ('E', 'H', 'Et', 'Ht')
# Both modes require a homogeneous exterior around the same sampling sphere.
exterior_materials = import_module('near-to-far-field').exterior_materials


def refinement_meshes(settings):
    """Refine the fixed physical region, extending PML to whole cells.

    Inner counts M=N-2*PML are refined to 2*ceil(r**level*M/2).
    h=physical_length/M. PML counts ceil(original_thickness/min(h)) retain
    at least the base thickness. Outer PEC walls can move by <one fine cell;
    physical bounds and source coordinates do not move. Actual h determines p.
    """
    if not np.isfinite(REFINEMENT_RATIO) or REFINEMENT_RATIO <= 1:
        raise ValueError('REFINEMENT_RATIO must be finite and >1.')
    bounds=np.asarray(settings['bounds'],float)
    cells=np.asarray(settings['cells'],int)
    h0=(bounds[:,1]-bounds[:,0])/cells
    pml=settings['pml_cells']
    inner=cells-2*pml
    physical=bounds+np.column_stack((pml*h0,-pml*h0))
    width=physical[:,1]-physical[:,0]
    meshes=[]
    for level in range(3):
        count=2*np.ceil(REFINEMENT_RATIO**level*inner/2).astype(int)
        spacing=width/count
        # Tolerance prevents an exact integer ratio from rounding one cell up.
        layers=int(np.ceil(np.max(pml*h0/spacing)-1e-12)) if pml else 0
        total=count+2*layers
        outer=physical+np.column_stack((-layers*spacing,layers*spacing))
        if meshes and np.any(spacing >= meshes[-1]['spacing']):
            raise ValueError('Refinement ratio gives duplicate grids after rounding; increase it.')
        meshes.append(dict(cells=tuple(int(n) for n in total),spacing=spacing,
                           bounds=outer,pml_cells=layers))
    return meshes,physical


def choose_sampling_sphere(physical, meshes):
    """Enclose the declared source/material sphere with a full stencil collar.

    Let b=max(source_radius, |material_center-source_center|+material_radius),
    d=min distance from source center to a physical wall, and
    delta=max_mesh sqrt(hx**2+hy**2+hz**2). Every trilinear corner is at most
    delta away from its sample, including all staggered Yee components.
    Require b+delta < R < d-delta. Auto R=(b+d)/2 maximizes the smaller gap.
    Geometry metadata must describe the actual source/material support; the
    additional native-material check catches resolved contrasts outside it.
    """
    center=np.asarray(fdtd_3d.CUSTOM_CENTER,float)
    material_center=np.asarray(fdtd_3d.SPHERE_CENTER,float)
    material_radius=float(fdtd_3d.SPHERE_RADIUS)
    if material_center.shape!=(3,) or not np.isfinite(material_center).all() or not np.isfinite(material_radius) or material_radius<=0:
        raise ValueError('Require a finite SPHERE_CENTER and positive SPHERE_RADIUS.')
    # A separable Gaussian can spread contrast out to the corner of its stencil.
    reach = max(np.linalg.norm(m['spacing'] * fdtd_3d.gaussian_radius_cells(m['spacing']))
                for m in meshes)
    enclosed=max(float(fdtd_3d.CUSTOM_RADIUS),np.linalg.norm(material_center-center)+material_radius+reach)
    wall=min(np.min(center-physical[:,0]),np.min(physical[:,1]-center))
    collar=max(np.linalg.norm(m['spacing']) for m in meshes)
    lower,upper=enclosed+collar,wall-collar
    if lower>=upper:
        raise ValueError(f'No safe extraction sphere: need R>{lower:.8g} and R<{upper:.8g}. '
                         'Enlarge the physical box, refine the base grid, or reduce/move the object; no solve started.')
    radius=(enclosed+wall)/2 if field_extraction.RADIUS is None else float(field_extraction.RADIUS)
    if not np.isfinite(radius) or not lower<radius<upper:
        raise ValueError(f'Extraction RADIUS={radius:g} is unsafe: require {lower:.8g}<R<{upper:.8g}; '
                         'set field_extraction.RADIUS=None for automatic selection.')
    sphere=field_extraction.sphere_points(physical,radius,field_extraction.N_THETA,field_extraction.N_PHI)
    sphere.update(enclosed_radius=enclosed,stencil_collar=collar,radius_min=lower,radius_max=upper)
    print(f'Safe sphere: enclosed radius={enclosed:.8g}, collar={collar:.8g}, '
          f'allowed R=({lower:.8g},{upper:.8g}), chosen R={radius:.8g}',flush=True)
    return sphere


def configure_grid():
    """Shared spectral/phase base grid, gentle refinement, common timestep.

    The existing planner selects N0; even rounding never coarsens that plan.
    Dt=min_over_levels CFL/(c_max*sqrt(sum(1/h_d**2))). Nt=ceil(T/Dt).
    All levels use dt=T/Nt and identical times: temporal interpolation is absent.
    This tests spatial refinement at a fixed small dt. Shared temporal/PML bias
    can cancel; Richardson estimates below do NOT bound the total field error.
    """
    settings=fdtd_3d.get_simulation_settings()
    grid_config=fdtd_3d.configure_grid(settings,apply=False)
    cells=tuple(2*int(np.ceil(n/2)) for n in grid_config['cells'])
    pml=(fdtd_3d.pml_length_to_cells(fdtd_3d.PML_length,settings['bounds'],cells)
         if settings['pml_cells'] else 0)
    settings=dict(settings,cells=cells,pml_cells=pml)
    meshes,physical=refinement_meshes(settings)
    sphere=choose_sampling_sphere(physical,meshes)
    center,radius=sphere['center'],sphere['radius']
    c_min,c_max=np.inf,0.0
    for level, mesh in enumerate(meshes):
        print('Checking material speed bounds:',mesh['cells'],flush=True)
        nodes=[np.linspace(lo,hi,n+1) for (lo,hi),n in zip(mesh['bounds'],mesh['cells'])]
        centers=[(q[:-1]+q[1:])/2 for q in nodes]
        # Reject any resolved epsilon/mu contrast in a stencil collar or exterior.
        background = exterior_materials(settings,nodes,centers,sphere)
        if level == 0:
            epsilon_b, mu_b = background
        else:
            np.testing.assert_allclose(background, (epsilon_b, mu_b), rtol=1e-12, atol=0)
        lo,hi=freq.material_speed_bounds(settings['epsilon'],settings['mu'],mesh['bounds'],mesh['cells'])
        c_min,c_max=min(c_min,lo),max(c_max,hi)
    target=min(settings['cfl']/(c_max*np.sqrt(np.sum(m['spacing']**-2))) for m in meshes)
    steps=int(np.ceil(settings['end_time']/target))
    dt=settings['end_time']/steps
    print(f'Target refinement ratio={REFINEMENT_RATIO:g}; common dt={dt:.8g}, Nt={steps}',flush=True)
    print('Fixed physical bounds:',physical.tolist(),'; sphere radius:',radius,flush=True)
    absorber = settings.get('pml_type', 'cpml').upper() if settings['pml_cells'] else 'PEC'
    for mesh in meshes:
        print('Actual cells:',mesh['cells'],'; h:',mesh['spacing'],
              f'; {absorber} thickness:',mesh['pml_cells']*mesh['spacing'],flush=True)
    return dict(settings=settings,grid_config=grid_config,meshes=meshes,
                steps=steps,dt=dt,physical_bounds=physical,center=center,radius=radius,
                n_theta=field_extraction.N_THETA,n_phi=field_extraction.N_PHI,
                sphere_safety={k:sphere[k] for k in ('enclosed_radius','stencil_collar','radius_min','radius_max')},
                c_min=c_min,c_max=c_max,epsilon_b=epsilon_b,mu_b=mu_b)


def run_level(plan, level, points):
    """Sample native Yee E/H at common times; return (Nt0+1,Q,3) histories.

    Uses fdtd_3d.custom_current unchanged (including its fixed spatial support).
    H is already time-aligned by yee_solver. Only surface histories are retained.
    """
    if level not in (0,1,2):
        raise ValueError('level must be 0,1,2.')
    settings=dict(plan['settings'])
    mesh=plan['meshes'][level]
    settings.update(bounds=mesh['bounds'],cells=mesh['cells'],pml_cells=mesh['pml_cells'])
    cells=mesh['cells']
    steps=plan['steps']
    nodes = [np.linspace(lo,hi,n+1) for (lo,hi),n in zip(settings['bounds'],cells)]
    mid = [(a[:-1]+a[1:])/2 for a in nodes]
    x,y,z=nodes; xc,yc,zc=mid
    e_axes=((xc,y,z),(x,yc,z),(x,y,zc))
    h_axes=((x,yc,zc),(xc,y,zc),(xc,yc,z))
    times,electric,magnetic=[],[],[]

    def record(time,E,centers,H):
        times.append(time)
        electric.append(np.column_stack([trilinear(v,a,points) for v,a in zip(E,e_axes)]))
        magnetic.append(np.column_stack([trilinear(v,a,points) for v,a in zip(H,h_axes)]))

    # The solver calls on_progress after initialization and after every step.
    # Throttle console writes; ETA estimates time stepping + sphere sampling.
    started = last_print = 0.0
    grid_label = f"Grid {level+1}/3 ({'x'.join(map(str,cells))})"

    def progress(done,total):
        nonlocal started,last_print
        now=perf_counter()
        if done==0:
            started=now
        if done not in (0,total) and now-last_print<0.5:
            return
        last_print=now
        elapsed=now-started
        remaining=elapsed*(total-done)/done if done else None
        eta=f"{remaining:8.1f}s" if remaining is not None else "       --"
        filled=int(25*done/total)
        bar='#'*filled+'-'*(25-filled)
        print(f"\r{grid_label} [{bar}] {100*done/total:5.1f}% "
              f"{done}/{total} | elapsed {elapsed:8.1f}s | ETA {eta}",
              end="\n" if done==total else "",flush=True)

    settings.update(time_steps=steps,on_frame=record,frame_every=1,on_progress=progress)
    absorber = settings.get('pml_type', 'cpml').upper() if settings['pml_cells'] else 'PEC'
    print(f"cells={cells}, spacing={mesh['spacing']}, dt={plan['dt']:.8g}, Nt={steps}, {absorber} cells={settings['pml_cells']}",flush=True)
    print(f"{grid_label}: initializing fields and {absorber}...",flush=True)
    try:
        solution=solve(**settings)
    except BaseException:
        print(flush=True)  # Keep an interruption/traceback off the progress line.
        raise
    np.testing.assert_allclose(times,np.arange(plan['steps']+1)*plan['dt'],rtol=1e-13,atol=1e-14)
    result = dict(times=np.asarray(times),E=np.asarray(electric),H=np.asarray(magnetic),
                cells=np.asarray(cells),spacing=mesh['spacing'],bounds=mesh['bounds'],
                dt=solution['dt'],steps=steps,pml_cells=settings['pml_cells'],
                material_note=material_label(solution))
    boundary = solution.get('pml', {})
    default_method = settings.get('pml_type', 'cpml') if settings['pml_cells'] else 'pec'
    result.update(pml_type=boundary.get('type', default_method),
                  cpml_kappa_max=boundary.get('kappa_max', settings.get('cpml_kappa_max', 1.)),
                  cpml_alpha_max=boundary.get('alpha_max', settings.get('cpml_alpha_max', .05)))
    if 'epsilon_fields' in solution:
        arrays = solution['epsilon_fields']
        result['epsilon_range'] = (min(a.min() for a in arrays), max(a.max() for a in arrays))
    return result


def space_time_norm(values, times, weights):
    """Surface L2 norm integrated in time, reading one (Q,3) frame at a time."""
    squared = np.array([np.sum(weights[:, None] * values[n]**2) for n in range(len(times))])
    return _integrated_surface_norm(squared, times)


def _integrated_surface_norm(squared, times):
    """Integrate squared surface norms on the last axis by the trapezoidal rule."""
    return np.sqrt(np.sum(np.diff(times) * (squared[..., :-1] + squared[..., 1:]) / 2, axis=-1))


def observed_order(d1,d2,spacings):
    """Solve D1/D2=(h0**p-h1**p)/(h1**p-h2**p) using actual spacings.

    Leading error assumed C(x,t)*h**p. Bisection uses the continuous p=0
    limit log(h0/h1)/log(h1/h2), avoiding the spurious 0/0 root at p=0.
    Returns NaN for zero differences or an order outside [-64,64].
    """
    h0,h1,h2=spacings
    if not (np.isfinite(spacings).all() and h0>h1>h2>0):
        raise ValueError('Require three strictly decreasing positive spacings.')
    if not np.isfinite([d1,d2]).all() or min(d1,d2)<=0:
        return np.nan
    a,b=np.log(h0/h1),np.log(h1/h2)
    target=np.log(d1)-np.log(d2)
    def log_ratio(p):
        if abs(p)<1e-8:
            return np.log(a/b)+p*(a+b)/2
        return np.log(abs(np.expm1(p*a)))-np.log(abs(np.expm1(-p*b)))
    low,high=-64.,64.
    if not log_ratio(low)<=target<=log_ratio(high):
        return np.nan
    for _ in range(80):
        mid=(low+high)/2
        if log_ratio(mid)<target: low=mid
        else: high=mid
    return (low+high)/2


def compare_levels(results, normals, weights):
    """Return four rows [D1,D2,relative_D1,relative_D2,p,estimated_relative_fine].

    BOTH relative differences use ||F_finest||_S,t as denominator, so their ratio
    preserves the observed order. No exact field is assumed. Nonpositive order
    or zero difference makes the Richardson estimate undefined (NaN).
    """
    spacings=np.array([r['spacing'][0] for r in results])
    times = results[0]['times']
    for result in results[1:]:
        np.testing.assert_allclose(result['times'], times, rtol=1e-13, atol=1e-14)

    # Per time, store only three squared surface norms: coarse-medium,
    # medium-fine, and the fine field used to normalize both differences.
    squared = {label: np.empty((3, len(times))) for label in LABELS}
    for field in ('E', 'H'):
        for n in range(len(times)):
            coarse, medium, fine = (level[field][n] for level in results)
            for i, values in enumerate((coarse - medium, medium - fine, fine)):
                squared[field][i, n] = np.sum(weights[:, None] * values**2)
                tangential = np.cross(normals, values)
                squared[field + 't'][i, n] = np.sum(weights[:, None] * tangential**2)

    table, curves = [], []
    for label in LABELS:
        d1, d2, reference = _integrated_surface_norm(squared[label], times)
        rel1,rel2 = (d1/reference,d2/reference) if reference > 0 else (np.nan,np.nan)
        order = observed_order(d1,d2,spacings)
        estimate = rel2/np.expm1(order*np.log(spacings[1]/spacings[2])) if np.isfinite(order) and order>0 else np.nan
        table.append([d1,d2,rel1,rel2,order,estimate])
        peak = np.sqrt(squared[label][2].max())
        pointwise = np.sqrt(squared[label][:2])
        curves.append(pointwise / peak if peak > 0 else np.full_like(pointwise, np.nan))
    return np.asarray(table), np.asarray(curves)


@scientific_plot
def save_plots(times, table, curves, output_dir, *, grid_cells, material_note=None,
               epsilon_range=None, sigma=None, boundary=None):
    """Plot differences with actual (Nx,Ny,Nz) counts, including PML cells.

    grid_cells contains the coarse, medium and fine counts from run results;
    never infer them from current settings when replotting saved experiments.
    """
    import matplotlib.pyplot as plt
    grid_names=[]
    for cells in grid_cells:
        nx,ny,nz=map(int,cells)
        grid_names.append(f'${nx}^3$' if nx==ny==nz else f'${nx}\\times{ny}\\times{nz}$')
    coarse,medium,fine=grid_names
    pair_labels=(f'{coarse} vs {medium}',f'{medium} vs {fine}')
    absorber = boundary_label(boundary)
    grid_note=f'Total cells: coarse {coarse}, medium {medium}, fine {fine} | {absorber}'
    setup = material_note or ''
    if epsilon_range is not None:
        low, high = epsilon_range
        setup = rf'$\varepsilon_{{\min}}={low:g},\ \varepsilon_{{\max}}={high:g}$'
    if sigma is not None:
        setup += rf'   Gaussian width $\sigma={sigma:g}$'
    fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True,layout='constrained')
    for i,ax in enumerate(axes.flat):
        ax.plot(times,100*curves[i,0],color=COLORS[0],label=pair_labels[0])
        ax.plot(times,100*curves[i,1],color=COLORS[1],ls='--',label=pair_labels[1])
        ax.set_title(FIELD_LABELS[i]+rf': observed $p = {table[i,4]:.2f}$')
        ax.set_xlabel('Time $t$ (solver units)'); ax.set_ylabel('Peak-normalized difference (%)')
        ax.grid(True);ax.legend()
    fig.suptitle('Field differences on the sampling sphere\n'+grid_note+'\n'+setup,fontsize=12)
    paths=save_figure(fig,output_dir/'sphere_difference', show_material=False);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
    x=np.arange(4)
    ax.bar(x-.18,100*table[:,2],.36,label=pair_labels[0],color=COLORS[0])
    ax.bar(x+.18,100*table[:,3],.36,label=pair_labels[1],color=COLORS[1])
    ax.set_xticks(x,FIELD_LABELS);ax.set_ylabel('Relative space-time difference (%)')
    ax.legend();ax.grid(axis='y');ax.set_title('Common finest-grid normalization')
    fig.suptitle(grid_note+'\n'+setup,fontsize=10)
    paths+=save_figure(fig,output_dir/'convergence_comparison', show_material=False);plt.close(fig)
    return paths


def main(output_dir=None):
    sigma = float(fdtd_3d.EPSILON_SMOOTHING_SIGMA)
    # Preserve the original sharp-interface output path.
    if output_dir is None:
        output_dir = OUTPUT_DIR / f'sigma_{sigma}' if sigma else OUTPUT_DIR
    output_dir = Path(output_dir)
    print(f'Sphere refinement: Gaussian width={sigma:g}, angular grid='
          f'{field_extraction.N_THETA} x {field_extraction.N_PHI}', flush=True)
    plan=configure_grid()
    points,normals,weights=sphere_quadrature(plan['radius'],plan['center'],plan['n_theta'],plan['n_phi'])
    print('Source and materials: fdtd_3d settings; differences are NOT exact errors.')
    print('Self-convergence cannot detect shared PML/model bias; p is measured, not forced to 2.')
    output_dir.mkdir(parents=True,exist_ok=True)
    # Save exact source/configuration text used, including user-defined callables.
    import inspect
    for module in (fdtd_3d,freq,field_extraction):
        (output_dir/(module.__name__+'_snapshot.py.txt')).write_text(inspect.getsource(module))
    results=[]
    for level in range(3):
        result=run_level(plan,level,points);results.append(result)
        name='x'.join(str(n) for n in result['cells'])
        settings=plan['settings']
        np.savez_compressed(output_dir/f'sphere_{name}.npz',**result,
                            points=points,normals=normals,weights=weights,
                            epsilon_smoothing_sigma=sigma,n_theta=plan['n_theta'],n_phi=plan['n_phi'],
                            physical_bounds=plan['physical_bounds'],
                            center=plan['center'],radius=plan['radius'],**plan['sphere_safety'],
                            pml_order=settings['pml_order'],pml_reflection=settings['pml_reflection'],
                            pml_sigma_max=np.asarray(settings['pml_sigma_max'] if settings['pml_sigma_max'] is not None else np.nan),
                            refinement_ratio=REFINEMENT_RATIO,cfl=settings['cfl'],end_time=settings['end_time'],
                            c_min=plan['c_min'],c_max=plan['c_max'],**{'grid_config_'+k:v for k,v in plan['grid_config'].items()})
    table,curves=compare_levels(results,normals,weights)
    header='field,D_coarse_medium,D_medium_fine,relative_D_coarse_medium,relative_D_medium_fine,observed_p,estimated_relative_fine_error'
    with (output_dir/'convergence.csv').open('w') as f:
        f.write(header+'\n')
        for label,row in zip(LABELS,table):
            f.write(label+','+','.join(f'{v:.12g}' for v in row)+'\n')
            print(f'{label}: differences={100*row[2]:.5g}%, {100*row[3]:.5g}%; p={row[4]:.4g}; conditional fine estimate={100*row[5]:.5g}%')
    for path in save_plots(results[0]['times'],table,curves,output_dir,
                           grid_cells=[result['cells'] for result in results],
                           material_note=material_label(results[-1]),
                           epsilon_range=results[-1].get('epsilon_range'), sigma=sigma,
                           boundary=results[-1]): print('Saved:',path)
    print('Data:',output_dir)
    return results,table


@scientific_plot
def run_exterior_refinement(output_dir=None):
    """Compare adjacent grids at three exterior points using the finest time-L2 norm."""
    import csv
    import matplotlib.pyplot as plt

    sigma = fdtd_3d.EPSILON_SMOOTHING_SIGMA
    plan = configure_grid()
    points, normals, weights = sphere_quadrature(plan['radius'], plan['center'],
                                                 plan['n_theta'], plan['n_phi'])
    directions = np.array([(1, 1, 1), (2, 3, 1), (3, -2, 1)])
    distance = 100 * np.sqrt(3)
    observers = plan['center'] + distance * directions / np.linalg.norm(directions, axis=1)[:, None]
    if output_dir is None:
        output_dir = OUTPUT_DIR.parent / 'nonuniform_exterior_refinement' / f'sigma_{sigma:g}'
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    reconstruct = import_module('near-to-far-field').reconstruct_fields
    fields = []
    counts = []
    for level in range(3):
        result = run_level(plan, level, points)
        surface = dict(center=plan['center'], radius=plan['radius'], points=points,
                       normals=normals, weights=weights, epsilon=plan['epsilon_b'],
                       mu=plan['mu_b'], times=result['times'], electric=result['E'],
                       magnetic=result['H'], material_note=result['material_note'])
        traces = [reconstruct(surface, observer) for observer in observers]
        # Axes: observer, field (E/H), observation time, Cartesian component.
        waves = np.array([[trace['electric'], trace['magnetic']] for trace in traces])
        times = np.array([trace['times'] for trace in traces])
        if level == 0:
            common_times = times
        else:
            np.testing.assert_allclose(times, common_times, rtol=0, atol=1e-12)
        fields.append(waves)
        counts.append(int(result['cells'][0]))
        np.savez_compressed(output_dir / f'N{counts[-1]}.npz', electric=waves[:, 0],
                            magnetic=waves[:, 1], times=times, observers=observers,
                            directions=directions, sigma=sigma, cells=result['cells'],
                            spacing=result['spacing'], radius=plan['radius'],
                            n_theta=plan['n_theta'], n_phi=plan['n_phi'],
                            material_note=result['material_note'],
                            pml_type=result['pml_type'],
                            cpml_kappa_max=result['cpml_kappa_max'],
                            cpml_alpha_max=result['cpml_alpha_max'])
        material_note = result['material_note']
        absorber = boundary_label(result)
        del result, surface

    def time_norm(waveforms):
        squared = np.sum(waveforms**2, axis=-1)
        intervals = np.diff(common_times, axis=1)[:, None, :]
        return np.sqrt(np.sum(intervals * (squared[..., 1:] + squared[..., :-1]) / 2, axis=-1))

    reference = time_norm(fields[-1])
    differences = []
    with (output_dir / 'direction_differences.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['N1','N2','dir_x','dir_y','dir_z','relative_L2_E','relative_L2_H'])
        for i in range(2):
            absolute = time_norm(fields[i] - fields[i+1])
            relative = np.divide(absolute, reference, out=np.full_like(absolute, np.nan),
                                 where=reference > 0)
            differences.append(relative)
            for direction, values in zip(directions, relative):
                writer.writerow([counts[i], counts[i+1], *direction, *values])
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8, 3.8), layout='constrained')
    for component, ax in enumerate(axes):
        for j, direction in enumerate(directions):
            ax.plot([0, 1], [100 * diff[j, component] for diff in differences],
                    marker=('o', 's', '^')[j], linestyle=('-', '--', ':')[j],
                    color=COLORS[j], label=str(tuple(map(int, direction))))
        ax.set_xticks([0, 1], [f'{counts[i]} vs {counts[i+1]}' for i in range(2)])
        ax.set(xlabel='Cells per axis', title=('E', 'H')[component])
    axes[0].set_ylabel('Relative time-$L^2$ difference (%)')
    axes[1].legend(title='Direction')
    fig.suptitle('Exterior reconstruction under grid refinement\n'
                 + material_note + rf', $\sigma={sigma:g}$ | ' + absorber)
    save_figure(fig, output_dir / 'direction_differences', show_material=False)
    plt.close(fig)
    print('Saved exterior reconstructions and grid differences:', output_dir)


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exterior', action='store_true', help='compare reconstructed exterior E/H')
    parser.add_argument('--sigma', type=float, help='override the physical Gaussian width for this run')
    parser.add_argument('--radius', type=float, help='use the same extraction radius across material runs; clearance is checked')
    parser.add_argument('--output-dir', type=Path, help='save histories, plots and table in this directory')
    parser.add_argument('--n-theta', type=int, help='number of polar sampling rings')
    parser.add_argument('--n-phi', type=int, help='number of azimuthal samples per ring')
    parser.add_argument('--refinement-ratio', type=float, help='successive spatial refinement factor')
    args = parser.parse_args()
    if args.radius is not None:
        field_extraction.RADIUS = args.radius
    if args.n_theta is not None:
        field_extraction.N_THETA = args.n_theta
    if args.n_phi is not None:
        field_extraction.N_PHI = args.n_phi
    if args.refinement_ratio is not None:
        REFINEMENT_RATIO = args.refinement_ratio
    if args.sigma is not None:
        fdtd_3d.EPSILON_SMOOTHING_SIGMA = args.sigma
    if args.exterior:
        run_exterior_refinement(args.output_dir)
    else:
        main(args.output_dir)
