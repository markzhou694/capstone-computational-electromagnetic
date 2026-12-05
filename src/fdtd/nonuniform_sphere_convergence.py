"""Sphere self-convergence for the fdtd_3d problem (three or more grids in the material study).

Material/source/box/CFL/time/PML settings come from fdtd_3d at call time.
The base mesh comes from fdtd_3d.configure_grid (freq.py phase/spectrum settings).
This entry explicitly requests automatic sizing, even if AUTO_GRID is False.
No dipole source, analytic solution or independent material model is substituted.
Edit the Run settings below, then run this file to record and compare the sphere fields.
Use --materials to select cases, --plan-only to preview or --plot-only to replot.
Physical parameters belong in fdtd_3d.py, phase tolerance in freq.py.
Use --exterior to compare the reconstructed E/H at three observers instead.
Optional --sigma sets fdtd_3d's Gaussian width in physical length units for this run.
"""
from pathlib import Path
from time import perf_counter
from importlib import import_module
import hashlib
import inspect
import json
from tempfile import TemporaryDirectory
from shutil import copyfile
import numpy as np
import fdtd_3d
import freq
import field_extraction
from yee_solver import solve
from sphere_error_analysis import sphere_quadrature
from figure_style import scientific_plot, save_figure, COLORS, FIELD_LABELS, material_label, sphere_sampling_label

# ===== Run settings: edit here, then click Run =====
T_END = 2.5              # Direct-pulse estimate, or a fixed end time such as 3.0; None inherits fdtd_3d.T_END.
TAIL_TIME = 0.0              # Extra solver time for delayed scattering when T_END is "auto".
MAX_DT = None                # Optional time-step cap. None uses the finest mesh's CFL limit.
RUN_MATERIAL = 'donut'       # See fdtd_3d.MATERIAL_SHAPES for the other geometries.
RUN_SIGMAS = (0, 0.01)     # Physical smoothing widths. Use (0.01,) for one case.
RUN_RADIUS = 0.48            # Extraction sphere radius, in solver length units.
BASE_CELLS = None            # None selects a common base automatically, or specify an even N.
MESH_LEVELS = 5              # Number of Yee meshes, at least 3.
REFINEMENT_RATIO = 1.15
STUDY_ANGULAR_COUNTS = (32, 64, 128,256)  # Each n records an n by n sphere grid.

OUTPUT_DIR = Path(__file__).resolve().parents[1]/'outputs'/'nonuniform_sphere_convergence'
LABELS = ('E', 'H', 'Et', 'Ht')
STUDY_MATERIALS = ('sphere', 'ellipsoid', 'graded_ellipsoid')
# Both modes require a homogeneous exterior around the same sampling sphere.
exterior_materials = import_module('near-to-far-field').exterior_materials


def refinement_meshes(settings, levels=3):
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
    for level in range(levels):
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


def simulation_settings():
    """Read solver settings and apply the recording duration used by this study."""
    settings = fdtd_3d.get_simulation_settings()
    if T_END is not None and T_END != "auto":
        settings['end_time'] = T_END
    if not np.isfinite(settings['end_time']) or settings['end_time'] <= 0:
        raise ValueError('T_END must be positive and finite.')
    return settings


def configure_grid(levels=3, base_cells=None, grid_config=None):
    """Shared spectral/phase base grid, gentle refinement, common timestep.

    The existing planner selects N0; even rounding never coarsens that plan.
    Dt=min_over_levels CFL/(c_max*sqrt(sum(1/h_d**2))). Nt=ceil(T/Dt).
    All levels use dt=T/Nt and identical times: temporal interpolation is absent.
    This tests spatial refinement at a fixed small dt. Shared temporal/PML bias
    can cancel; Richardson estimates below do NOT bound the total field error.
    """
    settings = simulation_settings()
    if grid_config is None:
        grid_config = fdtd_3d.configure_grid(settings, apply=False)
    cells=tuple(2*int(np.ceil(n/2)) for n in grid_config['cells'])
    if base_cells is not None:
        if base_cells % 2 or base_cells < max(cells):
            raise ValueError(f'--base-cells must be even and at least {max(cells)} for this material.')
        cells = (base_cells,) * 3
    pml=(fdtd_3d.pml_length_to_cells(fdtd_3d.PML_length,settings['bounds'],cells)
         if settings['pml_cells'] else 0)
    settings=dict(settings,cells=cells,pml_cells=pml)
    meshes,physical=refinement_meshes(settings, levels)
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
    if T_END == "auto":
        if not np.isfinite(TAIL_TIME) or TAIL_TIME < 0:
            raise ValueError('TAIL_TIME must be finite and nonnegative.')
        # All supplied geometries have mu=1 and eps bounded by these two values.
        # Gaussian averaging also respects that bound. Include sampled speeds
        # in case a user-supplied material is slower on the actual Yee grids.
        eps_bound = max(fdtd_3d.SPHERE_EPSILON, fdtd_3d.DEFAULT_EPSILON)
        slow_speed = min(c_min, 1 / np.sqrt(eps_bound))
        travel_time = (radius + fdtd_3d.CUSTOM_RADIUS) / slow_speed
        settings['end_time'] = fdtd_3d.CUSTOM_DURATION + travel_time + TAIL_TIME
        print(f"Auto end time: pulse {fdtd_3d.CUSTOM_DURATION:g} + straight-path travel "
              f"{travel_time:.8g} (c_min={slow_speed:.8g}) + tail {TAIL_TIME:g} "
              f"= {settings['end_time']:.8g}", flush=True)
    target=min(settings['cfl']/(c_max*np.sqrt(np.sum(m['spacing']**-2))) for m in meshes)
    if MAX_DT is not None:
        if not np.isfinite(MAX_DT) or MAX_DT <= 0:
            raise ValueError('MAX_DT must be positive and finite.')
        target = min(target, MAX_DT)
    steps=int(np.ceil(settings['end_time']/target))
    dt=settings['end_time']/steps
    print(f"Refinement ratio={REFINEMENT_RATIO:g}; record t=0 to {settings['end_time']:g}; "
          f"common dt={dt:.8g}, Nt={steps}, frames={steps+1}", flush=True)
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
    """Return in-memory E/H histories for one arbitrary set of points."""
    key = (1, len(points))
    return run_level_samplings(plan, level, {key: points}, scratch=None)[key]


def run_level_samplings(plan, level, samplings, scratch):
    """Record every angular grid from a single solve at this Yee resolution.

    samplings maps (n_theta, n_phi) to Cartesian points of shape (Q, 3).
    Each result contains E and time-aligned H of shape (steps+1, Q, 3).
    A caller-owned scratch directory stores the histories as NumPy memmaps.
    Pass None to keep small histories in memory.
    """
    if not 0 <= level < len(plan['meshes']):
        raise ValueError('level is outside the planned mesh sequence.')
    if not samplings:
        raise ValueError('Provide at least one set of sample points.')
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
    if scratch is not None:
        scratch = Path(scratch)
        scratch.mkdir(parents=True, exist_ok=True)
    times = np.empty(steps + 1)
    histories = {}
    samplers = {}
    for key, points in samplings.items():
        n_theta, n_phi = key
        if n_theta * n_phi != len(points):
            raise ValueError('Point count must equal n_theta * n_phi.')
        shape = (steps + 1, len(points), 3)
        histories[key] = {}
        samplers[key] = {}
        for field, axes in (('E', e_axes), ('H', h_axes)):
            samplers[key][field] = [field_extraction.trilinear_sampler(axis, points) for axis in axes]
            if scratch is None:
                histories[key][field] = np.empty(shape)
            else:
                path = scratch / f'level{level}_theta{n_theta}_phi{n_phi}_{field}.npy'
                histories[key][field] = np.lib.format.open_memmap(
                    path, mode='w+', dtype=np.float64, shape=shape)

    frame = 0
    def record(time,E,centers,H):
        nonlocal frame
        times[frame] = time
        for key, history in histories.items():
            for field, components in (('E', E), ('H', H)):
                for axis, sample in enumerate(samplers[key][field]):
                    history[field][frame, :, axis] = sample(components[axis])
        frame += 1

    # The solver calls on_progress after initialization and after every step.
    # Throttle console writes; ETA estimates time stepping + sphere sampling.
    started = last_print = 0.0
    grid_label = f"Grid {level+1}/{len(plan['meshes'])} ({'x'.join(map(str,cells))})"

    def progress(done,total):
        nonlocal started,last_print
        now=perf_counter()
        if done==0:
            started=now
        if done not in (0,total) and now-last_print<5.0:
            return
        last_print=now
        elapsed=now-started
        remaining=elapsed*(total-done)/done if done else None
        eta=f"{remaining:8.1f}s" if remaining is not None else "       --"
        filled=int(25*done/total)
        bar='#'*filled+'-'*(25-filled)
        print(f"{grid_label} [{bar}] {100*done/total:5.1f}% "
              f"{done}/{total} | elapsed {elapsed:8.1f}s | ETA {eta}",
              flush=True)

    settings.update(time_steps=steps,on_frame=record,frame_every=1,on_progress=progress)
    absorber = settings.get('pml_type', 'cpml').upper() if settings['pml_cells'] else 'PEC'
    print(f"cells={cells}, spacing={mesh['spacing']}, dt={plan['dt']:.8g}, Nt={steps}, {absorber} cells={settings['pml_cells']}",flush=True)
    print(f"{grid_label}: initializing fields and {absorber}...",flush=True)
    try:
        solution=solve(**settings)
    except BaseException:
        print(flush=True)  # Keep an interruption/traceback off the progress line.
        raise
    if frame != steps + 1:
        raise ValueError(f'Expected {steps+1} Yee frames, received {frame}.')
    np.testing.assert_allclose(times,np.arange(plan['steps']+1)*plan['dt'],rtol=1e-13,atol=1e-14)
    result = dict(times=times,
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
    for history in histories.values():
        if scratch is not None:
            history['E'].flush()
            history['H'].flush()
        history.update(result)
    return histories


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


def compare_levels(results, normals, weights, *, include_order_estimates=True):
    """Each row holds adjacent differences and relative differences.

    Legacy callers may include triplet orders and a Richardson estimate.

    Each level supplies E and H with shape (time, sphere point, component).
    Memory-mapped histories can be read one frame at a time. The temporary
    arrays scale with the number of sphere points plus the number of times.
    All relative differences use ||F_finest||_S,t as denominator, so their ratio
    preserves the observed order. No exact field is assumed. Nonpositive order
    or zero difference makes the Richardson estimate undefined (NaN).
    """
    spacings=np.array([r['spacing'][0] for r in results])
    times = results[0]['times']
    for result in results[1:]:
        np.testing.assert_allclose(result['times'], times, rtol=1e-13, atol=1e-14)

    # One row per adjacent difference, plus the common finest-grid reference.
    squared = {label: np.empty((len(results), len(times))) for label in LABELS}
    for field in ('E', 'H'):
        histories = [level[field] for level in results]
        shape = (len(times), len(weights), 3)
        if any(history.shape != shape for history in histories):
            raise ValueError(f'{field} histories must have shape {shape}.')
        for n in range(len(times)):
            for i, history in enumerate(histories):
                values = history[n]
                if i + 1 < len(histories):
                    values = values - histories[i+1][n]
                squared[field][i, n] = np.sum(weights[:, None] * values**2)
                tangential = np.cross(normals, values)
                squared[field + 't'][i, n] = np.sum(weights[:, None] * tangential**2)

    table, curves = [], []
    for label in LABELS:
        norms = _integrated_surface_norm(squared[label], times)
        differences, reference = norms[:-1], norms[-1]
        relative = differences/reference if reference > 0 else np.full_like(differences, np.nan)
        row = [*differences, *relative]
        if include_order_estimates:
            orders = [observed_order(d1, d2, spacings[i:i+3])
                      for i, (d1, d2) in enumerate(zip(differences, differences[1:]))]
            order = orders[-1]
            estimate = relative[-1]/np.expm1(order*np.log(spacings[-2]/spacings[-1])) if np.isfinite(order) and order>0 else np.nan
            row.extend([*orders, estimate])
        table.append(row)
        peak = np.sqrt(squared[label][-1].max())
        pointwise = np.sqrt(squared[label][:-1])
        curves.append(pointwise / peak if peak > 0 else np.full_like(pointwise, np.nan))
    return np.asarray(table), np.asarray(curves)


def pair_color(index):
    """Use the shared palette, then distinct Matplotlib tab colors for extra pairs."""
    if index < len(COLORS):
        return COLORS[index]
    import matplotlib.pyplot as plt
    return plt.get_cmap('tab10')(index % 10)


@scientific_plot
def save_plots(times, table, curves, output_dir, *, grid_cells, spacings, material_note=None,
               epsilon_range=None, sigma=None, boundary=None):
    """Plot the measured grid differences using the saved physical spacings."""
    import matplotlib.pyplot as plt
    grid_names=[]
    for cells in grid_cells:
        nx,ny,nz=map(int,cells)
        grid_names.append(f'${nx}^3$' if nx==ny==nz else f'${nx}\\times{ny}\\times{nz}$')
    pair_labels=[f'{a} vs {b}' for a, b in zip(grid_names, grid_names[1:])]
    pairs = len(pair_labels)
    grid_note=f"Total cells: {', '.join(grid_names)}"
    setup = material_note or ''
    if epsilon_range is not None:
        low, high = epsilon_range
        setup = rf'$\varepsilon_{{\min}}={low:g},\ \varepsilon_{{\max}}={high:g}$'
    if sigma is not None:
        setup += rf'   Gaussian width $\sigma={sigma:g}$'
    if isinstance(boundary, dict) and 'material_shape' in boundary:
        shape_label = str(boundary['material_shape']).replace('_', ' ')
        angular = rf"$N_\theta\times N_\phi={boundary['n_theta']}\times{boundary['n_phi']}$"
        setup = f'{shape_label.capitalize()}   {angular}   {setup}'
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, layout='constrained')
    for i, ax in enumerate(axes.flat):
        for j, label in enumerate(pair_labels):
            ax.plot(times, 100 * curves[i, j], color=pair_color(j),
                    linestyle=('-', '--', ':', '-.')[j % 4], label=label)
        ax.set_title(FIELD_LABELS[i])
        ax.set_ylabel('Peak-normalized difference (%)')
        ax.grid(True)
    for ax in axes[-1]:
        ax.set_xlabel('Time $t$ (solver units)')
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncol=min(pairs, 4))
    fig.suptitle('Field differences on the sampling sphere\n' + grid_note + '\n' + setup,
                 fontsize=12)
    paths = save_figure(fig, output_dir / 'sphere_difference', show_material=False)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 6.8), sharex=True, layout='constrained')
    from matplotlib.ticker import NullFormatter
    h = np.asarray(spacings, dtype=float)
    coarse_h = h[:-1]
    reference = (coarse_h / coarse_h[0])**2
    for i, ax in enumerate(axes.flat):
        measured = 100 * table[i, pairs:2*pairs]
        ax.plot(coarse_h, measured, 'o-', color=COLORS[0], label='Measured difference', zorder=3)
        # Offset the guide so that parallel curves remain distinguishable.
        positive = np.flatnonzero(np.isfinite(measured) & (measured > 0))
        if positive.size:
            j = positive[0]
            guide = 1.25 * measured[j] * reference / reference[j]
            ax.plot(coarse_h, guide, 'k--', label=r'$p=2$ reference')
        ax.set_title(FIELD_LABELS[i])
        ax.set_xscale('log')
        if np.any(measured > 0):
            ax.set_yscale('log')
        ax.set_xticks(coarse_h, [f'{value:.4g}' for value in coarse_h])
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_ylabel(r'Relative $L^2(I\times\Gamma)$ difference (%)')
        ax.grid(axis='y')
    axes.flat[0].invert_xaxis()
    for ax in axes[-1]:
        ax.set_xlabel(r'Coarser spacing $h_i$ of each grid pair')
    handles, labels = axes.flat[0].get_legend_handles_labels()
    # Include the reference legend even if the first field vanishes.
    legend = dict(zip(labels, handles))
    for ax in axes.flat[1:]:
        handles, labels = ax.get_legend_handles_labels()
        legend.update(zip(labels, handles))
    fig.legend(legend.values(), legend.keys(), loc='outside lower center', ncol=2)
    fig.suptitle('Grid refinement on the sampling sphere\n' + grid_note + '\n' + setup,
                 fontsize=12)
    paths += save_figure(fig, output_dir / 'sphere_order', show_material=False)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
    x=np.arange(4)
    width = .76/pairs
    for j, label in enumerate(pair_labels):
        ax.bar(x + (j-(pairs-1)/2)*width,100*table[:,pairs+j],width,label=label,color=pair_color(j))
    ax.set_xticks(x,FIELD_LABELS);ax.set_ylabel('Relative space-time difference (%)')
    ax.legend();ax.grid(axis='y');ax.set_title('Common finest-grid normalization')
    fig.suptitle(grid_note+'\n'+setup,fontsize=10)
    paths+=save_figure(fig,output_dir/'convergence_comparison', show_material=False);plt.close(fig)
    return paths


@scientific_plot
def save_tangential_map(coarse, fine, normals, weights, directory, sigma, amplitude=None):
    """Map both tangential fields at the fine-grid peak of the surface electric norm."""
    import matplotlib.pyplot as plt

    n_theta, n_phi = int(fine['n_theta']), int(fine['n_phi'])
    coarse_n, fine_n = (mesh_name(level['cells'])[1:] for level in (coarse, fine))
    radius = float(fine['radius'])
    material = str(fine.get('material_shape', '')).replace('_', ' ').capitalize()
    electric = fine['E']
    norm_squared = []
    for frame in electric:
        tangent = np.cross(normals, frame)  # Same magnitude as the tangential projection.
        norm_squared.append(np.sum(weights[:, None] * tangent**2))
    peak = np.argmax(norm_squared)
    time = fine['times'][peak]
    fine_e = electric[peak].copy()
    del electric
    maps = []
    for field in ('E', 'H'):
        values = fine_e if field == 'E' else fine['H'][peak].copy()
        difference = values - coarse[field][peak]
        for vectors in (values, difference):
            magnitude = np.linalg.norm(np.cross(normals, vectors), axis=1)
            maps.append(magnitude.reshape(n_theta, n_phi))

    fig, axes = plt.subplots(2, 2, figsize=(10.2, 5.9), sharex=True, sharey=True,
                             layout='constrained')
    angular = sphere_sampling_label(fine, show_total=False)
    source_label = '' if amplitude is None else rf'   $J_0={amplitude:g}$'
    fig.suptitle(rf'{material}   $R={radius:g}$   $\sigma={sigma:g}$   $t={time:.4f}$' + source_label
                 + '\n' + angular, fontsize=14)
    half_cell = 180 / n_phi
    for index, (ax, values) in enumerate(zip(axes.flat, maps)):
        field = 'E' if index < 2 else 'H'
        if index % 2:
            title = rf'$|\Delta \mathbf{{{field}}}_t|$  ($N={coarse_n}$ vs. ${fine_n}$)'
            cmap = 'magma'
        else:
            title = rf'$|\mathbf{{{field}}}_t|$  ($N={fine_n}$)'
            cmap = 'viridis'
        # Phi samples are centered at 0, dphi, ...; split the seam cell at 0/360.
        periodic = np.column_stack((values, values[:, 0]))
        im = ax.imshow(periodic, extent=(-half_cell, 360+half_cell, 180, 0),
                       origin='upper', interpolation='nearest', cmap=cmap, vmin=0)
        ax.set(title=title, xlim=(0, 360), xticks=[0, 90, 180, 270, 360],
               yticks=[0, 45, 90, 135, 180])
        fig.colorbar(im, ax=ax, shrink=.82, format='%.1e')
    for ax in axes[:, 0]:
        ax.set_ylabel(r'$\theta$ (deg)')
    for ax in axes[-1]:
        ax.set_xlabel(r'$\varphi$ (deg)')
    paths = save_figure(fig, directory / f'tangential_map_N{coarse_n}_N{fine_n}', show_material=False)
    plt.close(fig)
    print(f'Peak frame {peak}, t={time:.9g}. Saved {paths[0]} and {paths[1]}.')
    return time, maps


def save_sphere_comparison(results, normals, weights, output_dir, sigma, tag, amplitude=None):
    """Save the convergence curves, summary, and tangential maps for one angular grid."""
    table, curves = compare_levels(results, normals, weights, include_order_estimates=False)
    output_dir.mkdir(parents=True, exist_ok=True)
    if len(results) == 3:
        names = ['coarse_medium', 'medium_fine']
    else:
        names = [f'{i}_{i+1}' for i in range(1, len(results))]
    columns = ['D_'+n for n in names] + ['relative_D_'+n for n in names]
    spacings = [r['spacing'][0] for r in results]
    grids = '-'.join(mesh_name(r['cells']) for r in results)
    np.savez_compressed(output_dir/f'convergence_data_{tag}_{grids}.npz', fields=LABELS, columns=columns,
                        cells=[r['cells'] for r in results], spacing=[r['spacing'] for r in results],
                        times=results[0]['times'], adjacent_peak_normalized=curves, metrics=table)
    with (output_dir / f'convergence_{tag}_{grids}.csv').open('w') as stream:
        stream.write('field,' + ','.join(columns) + '\n')
        for label, row in zip(LABELS, table):
            stream.write(label + ',' + ','.join(f'{v:.12g}' for v in row) + '\n')
            print(f'{label}: relative differences (%)={100*row[len(names):2*len(names)]}')
    finest = results[-1]
    for path in save_plots(results[0]['times'], table, curves, output_dir,
                           grid_cells=[r['cells'] for r in results],
                           spacings=spacings,
                           epsilon_range=finest.get('epsilon_range'), sigma=sigma,
                           boundary=finest, material_note=finest.get('material_note')):
        print('Saved:', path)
    save_tangential_map(results[-2], finest, normals, weights, output_dir, sigma, amplitude)
    return table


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
    print('Self-convergence cannot detect shared PML/model bias; the dashed line is a second-order slope guide.')
    output_dir.mkdir(parents=True,exist_ok=True)
    # Save exact source/configuration text used, including user-defined callables.
    for module in (fdtd_3d,freq,field_extraction):
        (output_dir/(module.__name__+'_snapshot.py.txt')).write_text(inspect.getsource(module))
    config = study_configuration(plan, fdtd_3d.MATERIAL_SHAPE, [plan['n_theta']])
    tag = parameter_tag(config, plan['n_theta'], plan['n_phi'])
    results=[]
    for level in range(3):
        result=run_level(plan,level,points);results.append(result)
        name=mesh_name(result['cells'])
        settings=plan['settings']
        np.savez_compressed(output_dir/f'sphere_{tag}_{name}.npz',**result,
                            points=points,normals=normals,weights=weights,
                            epsilon_smoothing_sigma=sigma,n_theta=plan['n_theta'],n_phi=plan['n_phi'],
                            physical_bounds=plan['physical_bounds'],
                            center=plan['center'],radius=plan['radius'],**plan['sphere_safety'],
                            pml_order=settings['pml_order'],pml_reflection=settings['pml_reflection'],
                            pml_sigma_max=np.asarray(settings['pml_sigma_max'] if settings['pml_sigma_max'] is not None else np.nan),
                            refinement_ratio=REFINEMENT_RATIO,cfl=settings['cfl'],end_time=settings['end_time'],
                            c_min=plan['c_min'],c_max=plan['c_max'],**{'grid_config_'+k:v for k,v in plan['grid_config'].items()})
    results[-1].update(n_theta=plan['n_theta'], n_phi=plan['n_phi'],
                       radius=plan['radius'], material_shape=config['material'])
    table=save_sphere_comparison(results,normals,weights,output_dir,sigma,tag,config['parameters']['CUSTOM_AMPLITUDE'])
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
    config = study_configuration(plan, fdtd_3d.MATERIAL_SHAPE, [plan['n_theta']])
    tag = parameter_tag(config, plan['n_theta'], plan['n_phi'])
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
        np.savez_compressed(output_dir / f'exterior_{tag}_{mesh_name(result["cells"])}.npz', electric=waves[:, 0],
                            magnetic=waves[:, 1], times=times, observers=observers,
                            directions=directions, sigma=sigma, cells=result['cells'],
                            spacing=result['spacing'], radius=plan['radius'],
                            n_theta=plan['n_theta'], n_phi=plan['n_phi'],
                            material_note=result['material_note'],
                            pml_type=result['pml_type'],
                            cpml_kappa_max=result['cpml_kappa_max'],
                            cpml_alpha_max=result['cpml_alpha_max'])
        material_note = result['material_note']
        del result, surface

    def time_norm(waveforms):
        squared = np.sum(waveforms**2, axis=-1)
        intervals = np.diff(common_times, axis=1)[:, None, :]
        return np.sqrt(np.sum(intervals * (squared[..., 1:] + squared[..., :-1]) / 2, axis=-1))

    reference = time_norm(fields[-1])
    differences = []
    grids = '-'.join(mesh_name(mesh['cells']) for mesh in plan['meshes'])
    with (output_dir / f'direction_differences_{tag}_{grids}.csv').open('w', newline='') as stream:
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
                 + material_note + rf', $\sigma={sigma:g}$')
    save_figure(fig, output_dir / 'direction_differences', show_material=False)
    plt.close(fig)
    print('Saved exterior reconstructions and grid differences:', output_dir)


def study_configuration(plan, material, counts):
    """Describe the physical and numerical setup used when resuming a case."""
    settings = plan['settings']
    parameters = {name: value for name, value in vars(fdtd_3d).items()
                  if name.startswith(('CUSTOM_', 'SPHERE_'))}
    numerical = {key: value for key, value in settings.items() if not callable(value)}
    functions = (fdtd_3d.epsilon, fdtd_3d.ellipsoid_semiaxes, fdtd_3d.smoothed_epsilon,
                 fdtd_3d.gaussian_radius_cells, fdtd_3d.mu, fdtd_3d.custom_current,
                 fdtd_3d.current_waveform)
    config = dict(material=material, sigma=float(fdtd_3d.EPSILON_SMOOTHING_SIGMA),
                  epsilon_background=fdtd_3d.DEFAULT_EPSILON, parameters=parameters,
                  settings=numerical, dt=plan['dt'], steps=plan['steps'], meshes=plan['meshes'],
                  center=plan['center'], radius=plan['radius'], angular_counts=list(counts),
                  material_and_source={f.__name__: inspect.getsource(f) for f in functions})
    return json.loads(json.dumps(config, default=lambda x: np.asarray(x).tolist()))


def mesh_name(cells):
    nx, ny, nz = cells
    return f'N{nx}' if nx == ny == nz else f'N{nx}x{ny}x{nz}'


def parameter_tag(config, n_theta, n_phi):
    """Label data with the physical and sampling settings saved for this run."""
    params = config['parameters']
    settings = config['settings']
    direction = '_'.join(f'{v:g}' for v in params['CUSTOM_DIRECTION'])
    boundary = settings['pml_type'] if settings['pml_cells'] else 'pec'
    return (f"{config['material']}_eps{params['SPHERE_EPSILON']:g}_sigma{config['sigma']:g}"
            f"_R{config['radius']:g}_J{direction}_{boundary}_T{settings['end_time']:g}"
            f"_theta{n_theta}_phi{n_phi}")


def study_directory(group_dir, config):
    """Resume a matching old layout or select a directory keyed by the full setup."""
    legacy = group_dir / 'study.json'
    if legacy.is_file() and json.loads(legacy.read_text()) == config:
        return group_dir
    encoded = json.dumps(config, sort_keys=True, separators=(',', ':')).encode()
    digest = hashlib.sha256(encoded).hexdigest()[:16]
    base = mesh_name(config['meshes'][0]['cells'])
    return group_dir / f"run_{base}_eps{config['parameters']['SPHERE_EPSILON']:g}_{digest}"


def archive_path(case_dir, cells, count, config):
    name = mesh_name(cells)
    folder = case_dir / 'surfaces' / name
    path = folder / f'sphere_{parameter_tag(config, count, count)}_{name}.npz'
    legacy = folder / f'sphere_{name}_theta{count}_phi{count}.npz'
    return legacy if not path.exists() and legacy.is_file() else path


def latest_surface_study(group, counts, grids, radius):
    """Select a completed matching recording by surface-file times, not figure times."""
    parameters = {k: v for k, v in vars(fdtd_3d).items() if k.startswith(('CUSTOM_', 'SPHERE_'))}
    parameters = json.loads(json.dumps(parameters))
    settings = {k: v for k, v in simulation_settings().items()
                if not callable(v) and k not in ('cells', 'pml_cells')}
    if T_END == 'auto':
        del settings['end_time']
    settings = json.loads(json.dumps(settings))
    candidates = []
    for manifest in group.glob('**/study.json'):
        config = json.loads(manifest.read_text())
        if config['parameters'] != parameters or (radius is not None and config['radius'] != radius):
            continue
        if any(config['settings'].get(k) != v for k, v in settings.items()):
            continue
        functions = config['material_and_source']
        if any(functions.get(k) != inspect.getsource(getattr(fdtd_3d, k))
               for k in ('custom_current', 'current_waveform', 'epsilon', 'smoothed_epsilon', 'mu',
                         'ellipsoid_semiaxes', 'gaussian_radius_cells')):
            continue
        if not set(counts).issubset(config['angular_counts']):
            continue
        cells = [mesh['cells'] for mesh in config['meshes']] if grids is None else [(n, n, n) for n in grids]
        paths = [archive_path(manifest.parent, mesh, count, config) for mesh in cells for count in counts]
        if all(path.is_file() for path in paths):
            candidates.append((max(path.stat().st_mtime_ns for path in paths), manifest.parent))
    if candidates:
        return max(candidates)[1]
    raise FileNotFoundError(f'No completed matching sphere data in {group} for J0={fdtd_3d.CUSTOM_AMPLITUDE:g}, '
                            f'sampling={counts}. Run nonuniform_sphere_convergence.py.')


def refresh_tangential_map(stem, group_dir, count):
    """Replace the fixed PNG/PDF after both run-specific figures have been rendered."""
    directory = group_dir / 'latest' / f'theta{count}_phi{count}'
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as scratch:
        for ext in ('.png', '.pdf'):
            copyfile(stem.with_suffix(ext), Path(scratch) / ('tangential_map' + ext))
        for path in Path(scratch).iterdir():
            path.replace(directory / path.name)
    print('Updated:', directory / 'tangential_map.png', flush=True)


def plot_material_case(case_dir, config, counts, *, latest_group=None):
    from nonuniform_surface_results import load_level_histories
    for count in counts:
        paths = [archive_path(case_dir, mesh['cells'], count, config) for mesh in config['meshes']]
        for path in paths:
            if not path.is_file():
                raise FileNotFoundError(f'Missing sphere data: {path}')
        with TemporaryDirectory(dir=case_dir, prefix='.analysis-') as scratch:
            results, normals, weights = load_level_histories(paths, Path(scratch))
            # Early archives can omit the angular counts recorded in the manifest.
            for key in ('n_theta', 'n_phi'):
                results[-1].setdefault(key, count)
            save_sphere_comparison(results, normals, weights,
                                   case_dir / f'theta{count}_phi{count}', config['sigma'],
                                   parameter_tag(config, count, count), config['parameters']['CUSTOM_AMPLITUDE'])
            if latest_group is not None:
                pair = '_'.join(mesh_name(m['cells']) for m in config['meshes'][-2:])
                stem = case_dir / f'theta{count}_phi{count}' / f'tangential_map_{pair}'
                refresh_tangential_map(stem, latest_group, count)
            del results


def record_material_case(case_dir, config, plan, counts):
    """Commit all angular archives for a mesh together, after a successful solve."""
    geometry = {(n, n): sphere_quadrature(plan['radius'], plan['center'], n, n)
                for n in counts}
    points = {key: values[0] for key, values in geometry.items()}
    for level, mesh in enumerate(plan['meshes']):
        paths = [archive_path(case_dir, mesh['cells'], n, config) for n in counts]
        target = paths[0].parent
        if target.exists():
            if not all(path.is_file() for path in paths):
                raise ValueError(f'Incomplete archived mesh in {target}. Use a new --output-dir.')
            print('Using saved mesh:', target, flush=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent, prefix='.recording-') as scratch:
            staging = Path(scratch) / 'archives'
            staging.mkdir()
            results = run_level_samplings(plan, level, points, scratch)
            for n, path in zip(counts, paths):
                positions, normals, weights = geometry[n, n]
                np.savez_compressed(
                    staging / path.name, **results[n, n], points=positions, normals=normals,
                    weights=weights, center=plan['center'], radius=plan['radius'], n_theta=n, n_phi=n,
                    epsilon_b=plan['epsilon_b'], mu_b=plan['mu_b'], physical_bounds=plan['physical_bounds'],
                    material_shape=config['material'], epsilon_smoothing_sigma=config['sigma'],
                    study_config=json.dumps(config), **plan['sphere_safety'])
            del results
            staging.rename(target)
        print('Saved sphere histories:', target, flush=True)


def run_material_study(output_dir=None, materials=STUDY_MATERIALS, counts=STUDY_ANGULAR_COUNTS,
                       *, plan_only=False, plot_only=False, levels=4, base_cells=None, grid_config=None):
    """Solve three or more Yee meshes per material and replay the full-vector sphere data."""
    if isinstance(levels, bool) or not isinstance(levels, (int, np.integer)) or levels < 3:
        raise ValueError('Material studies need at least three mesh levels.')
    if plan_only and plot_only:
        raise ValueError('Choose one of plan_only and plot_only.')
    if not materials or any(case not in fdtd_3d.MATERIAL_SHAPES for case in materials):
        raise ValueError(f'Choose materials from {fdtd_3d.MATERIAL_SHAPES}.')
    counts = tuple(sorted(set(counts)))
    if not counts or any(not isinstance(n, (int, np.integer)) or n < 4 for n in counts):
        raise ValueError('Square angular grids need at least four samples per axis.')
    root = Path(output_dir) if output_dir is not None else OUTPUT_DIR / 'material_study'
    sigma = float(fdtd_3d.EPSILON_SMOOTHING_SIGMA)
    original_shape = fdtd_3d.MATERIAL_SHAPE
    try:
        for material in dict.fromkeys(materials):
            fdtd_3d.MATERIAL_SHAPE = material
            group_dir = root / material / f'sigma_{sigma}'
            print(f'Material={material}, sigma={sigma:g}, angular grids={counts}', flush=True)
            if plot_only:
                case_dir = latest_surface_study(group_dir, counts, None, field_extraction.RADIUS)
                config = json.loads((case_dir / 'study.json').read_text())
                plot_material_case(case_dir, config, counts, latest_group=group_dir)
                continue
            plan = configure_grid(levels, base_cells, grid_config)
            config = study_configuration(plan, material, counts)
            case_dir = study_directory(group_dir, config)
            manifest = case_dir / 'study.json'
            raw_bytes = levels * (plan['steps'] + 1) * sum(n*n for n in counts) * 6 * 8
            print(f'{levels} meshes: {raw_bytes / 2**30:.2f} GiB of E/H before compression. '
                  f'Output: {case_dir}', flush=True)
            if plan_only:
                continue
            case_dir.mkdir(parents=True, exist_ok=True)
            if manifest.exists():
                if json.loads(manifest.read_text()) != config:
                    raise ValueError(f'Existing setup differs in {case_dir}. Use a new --output-dir.')
            else:
                if (case_dir / 'surfaces').exists():
                    raise ValueError(f'Found surface files without a setup in {case_dir}. Use a new --output-dir.')
                with TemporaryDirectory(dir=case_dir) as scratch:
                    staged = Path(scratch) / manifest.name
                    staged.write_text(json.dumps(config, indent=2) + '\n')
                    staged.replace(manifest)
            # Use the same active epsilon callable and base Ex lattice as this case.
            # A saved study can be plotted later without evaluating the current material.
            base = plan['meshes'][0]
            preview_stem = case_dir / f"epsilon_{mesh_name(base['cells'])}"
            if not all(preview_stem.with_suffix(ext).is_file() for ext in ('.png', '.pdf')):
                from plot_gaussian_epsilon import save_preview
                preview_settings = dict(plan['settings'], bounds=base['bounds'], cells=base['cells'])
                for path in save_preview(base['cells'], settings=preview_settings, output_dir=case_dir):
                    print('Saved material preview:', path, flush=True)
            record_material_case(case_dir, config, plan, counts)
            plot_material_case(case_dir, config, counts, latest_group=group_dir)
    finally:
        fdtd_3d.MATERIAL_SHAPE = original_shape


def cli(argv=None):
    global REFINEMENT_RATIO
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exterior', action='store_true', help='compare reconstructed exterior E/H')
    parser.add_argument('--sigma', type=float, help='override the physical Gaussian width for this run')
    parser.add_argument('--radius', type=float, help='use the same extraction radius across material runs; clearance is checked')
    parser.add_argument('--output-dir', type=Path, help='save histories, plots and table in this directory')
    parser.add_argument('--n-theta', type=int, help='number of polar sampling rings')
    parser.add_argument('--n-phi', type=int, help='number of azimuthal samples per ring')
    parser.add_argument('--refinement-ratio', type=float, help='successive spatial refinement factor')
    parser.add_argument('--base-cells', type=int, help='fix the same even base count per axis across material cases')
    parser.add_argument('--levels', type=int, help='material-study mesh count, at least 3 (default 4)')
    parser.add_argument('--materials', nargs='+', choices=fdtd_3d.MATERIAL_SHAPES,
                        help='dielectric cases (default: sphere ellipsoid graded_ellipsoid)')
    parser.add_argument('--angular-counts', nargs='+', type=int,
                        help='square angular grids recorded together (default: 64 128 256)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--plan-only', action='store_true', help='check geometry, grids and data volume')
    mode.add_argument('--plot-only', action='store_true', help='regenerate plots from saved material studies')
    args = parser.parse_args(argv)
    legacy = args.exterior or args.n_theta is not None or args.n_phi is not None
    if legacy and (args.materials or args.angular_counts or args.plan_only or args.plot_only
                   or args.levels is not None or args.base_cells is not None):
        parser.error('--exterior/--n-theta/--n-phi select a single legacy run; use --angular-counts for material studies')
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
    use_run_settings = not legacy and all(value is None for value in (
        args.materials, args.sigma, args.radius, args.refinement_ratio,
        args.levels, args.base_cells, args.angular_counts))
    if use_run_settings:
        if not RUN_SIGMAS or any(not np.isfinite(s) or s < 0 for s in RUN_SIGMAS):
            parser.error('RUN_SIGMAS must contain one or more nonnegative finite widths.')
        if RUN_MATERIAL not in fdtd_3d.MATERIAL_SHAPES:
            parser.error(f'Choose RUN_MATERIAL from {fdtd_3d.MATERIAL_SHAPES}.')
        field_extraction.RADIUS = RUN_RADIUS
        widths = RUN_SIGMAS
        plans = {}
        common_base = BASE_CELLS
        original_shape = fdtd_3d.MATERIAL_SHAPE
        original_sigma = fdtd_3d.EPSILON_SMOOTHING_SIGMA
        try:
            fdtd_3d.MATERIAL_SHAPE = RUN_MATERIAL
            if not args.plot_only:
                for sigma in widths:
                    fdtd_3d.EPSILON_SMOOTHING_SIGMA = sigma
                    plans[sigma] = fdtd_3d.configure_grid(simulation_settings(), apply=False)
                required = max(max(plan['cells']) for plan in plans.values())
                if common_base is None:
                    common_base = required + required % 2
                elif not isinstance(common_base, (int, np.integer)) or common_base % 2 or common_base < required:
                    parser.error(f'BASE_CELLS must be even and at least {required} for all widths.')
                print(f'{RUN_MATERIAL}: common base N={common_base}', flush=True)
            for sigma in widths:
                fdtd_3d.EPSILON_SMOOTHING_SIGMA = sigma
                run_material_study(args.output_dir or OUTPUT_DIR / f'{RUN_MATERIAL}_{MESH_LEVELS}levels',
                                   materials=(RUN_MATERIAL,), counts=STUDY_ANGULAR_COUNTS,
                                   levels=MESH_LEVELS, base_cells=common_base, grid_config=plans.get(sigma),
                                   plan_only=args.plan_only, plot_only=args.plot_only)
        finally:
            fdtd_3d.MATERIAL_SHAPE = original_shape
            fdtd_3d.EPSILON_SMOOTHING_SIGMA = original_sigma
    elif args.exterior:
        run_exterior_refinement(args.output_dir)
    elif legacy:
        main(args.output_dir)
    else:
        run_material_study(args.output_dir, args.materials or STUDY_MATERIALS,
                           args.angular_counts or STUDY_ANGULAR_COUNTS,
                           plan_only=args.plan_only, plot_only=args.plot_only,
                           levels=args.levels or 4, base_cells=args.base_cells)


if __name__ == '__main__':
    cli()
