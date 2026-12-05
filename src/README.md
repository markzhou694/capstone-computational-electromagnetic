# Project source code

**AI assistants: store all newly created project code in this directory.**
Read the root [AGENTS.md](../AGENTS.md) and the shared
[project rules](../docs/PROJECT_RULES.md) before working.

- Put Python (`.py`) and MATLAB (`.m`) modules here. Start with simple files;
  introduce subdirectories only when useful.
- Put supporting executable scripts in `src/scripts/`, tests in `src/tests/`,
  and computational notebooks in `src/notebooks/` if those are needed. These
  are placement conventions, not folders or implementations already created.
- Keep collaboration notes, derivations, references, and progress records in
  `docs/`; do not use `docs/` or the repository root to store source code.
- Do not commit virtual environments, credentials, caches, generated results,
  or large datasets with the code. Record how to reproduce approved results.
- Record each change in [docs/TIMELINE.md](../docs/TIMELINE.md) and update
  [docs/PROJECT_STATUS.md](../docs/PROJECT_STATUS.md) as appropriate.

## 3D FDTD

The active FDTD folder contains only:

```text
fdtd/
  fdtd_3d.py      Editable parameters/current and run entry point
  plot_fields.py E/H sampling, plots and PNG/PDF/GIF export
  figure_style.py Shared scientific fonts, colors and static export
  yee_solver.py  Reusable uniform-medium 3D Yee solver
  err_analysis.py Original PML/reference-box comparison only
  sphere_convergence.py Short entry: settings, grid sweep, errors and observed orders
  sphere_error_analysis.py Shared sphere sampling, exact comparison and plotting
```

Run `python src/fdtd/fdtd_3d.py` from the repository root with NumPy,
Matplotlib and Pillow installed. Outputs go to `src/outputs/`.
Calling formats and mathematical expressions are in the Python docstrings.

All example inputs and plots use normalized units. In `yee_solver.py`,
`MU0 = EPSILON0 = 1.0` and `C0 = 1/sqrt(MU0*EPSILON0)`; the solver also
calculates its wave speed from the supplied epsilon and mu for each run.
In `fdtd_3d.py`, `T_END=10`, `CUSTOM_DURATION=6`, `CUSTOM_FREQUENCY=0.5`
(cycles per time unit), and `CUSTOM_AMPLITUDE=1`. Geometry is unchanged
numerically. These are a new normalized test's parameters, not a conversion
preserving the former SI experiment. Source functions use t directly;
there are no ns/GHz conversions. PML strength is calculated in the same
units from the layer thickness, impedance and target reflection.

For clearer oscillations, `plot_fields.py` shows a signed field component
on each slice. Set `SLICE_COMPONENT` to `"x"`, `"y"`, or `"z"` there (default
`"z"`). Red is positive, blue is negative, and near-white is zero. Colors use
one fixed symmetric-log scale across the GIF, with a linear region near
zero so weaker fields remain visible. The colorbar values are field values.
Arrows are thicker and rescaled in each frame. Length is proportional to the
square root of field magnitude, making weaker vectors visible; direction is
unchanged. `ARROW_LENGTH` controls their largest displayed length
as a fraction of the shortest box side. Compare the fixed colorbar values for amplitude changes between frames.
Spatial and time axes use solver units; an SI interpretation requires choosing
a physical length scale. Spatial averaging to cell centers is unchanged.

### Presentation figures

Run `python src/scripts/refresh_presentation_figures.py` from the repository
root to rebuild the available saved experiments under `src/outputs/presentation/`.
This script does not run FDTD. It selects the active sphere sweep from its CSV,
checks the corresponding NPZ metrics, and records source hashes in a manifest.
The current-source FFT is recomputed separately from current source settings.
Directories represent separate experiments, not a matched method comparison.

Static Matplotlib figures now share a white background, readable mathematical
labels, restrained colors and distinct line styles. Exports include 300 dpi PNG
for slides and vector PDF for LaTeX. Sphere errors are displayed as percentages;
the convergence legend reports a fit to the saved data. No samples are smoothed
or removed. Original numerical results and original output figures are retained
by the refresh script. The HTML viewer is unchanged. Existing volume animations
and final PML slices lack saved raw frames and take the new style on the next run.

In `err_analysis.py`, `simulation_time(a,b,B,c,dt)` returns the last safe
grid time with a 1.5 dt reserve. `result = fdtd_with_pml(T,dt)` uses the grid
and PML parameters from fdtd_3d and always passes its custom_current.
`result["electric"]` and `result["magnetic"]` contain three native Yee arrays,
both at T, over the full grid. The result also includes physical_bounds,
physical_lengths=(Lx,Ly,Lz), grid coordinates/spacing, timing,
material constants and PML settings. Physical dimensions exclude the PML
layers. No plots are generated.

`reference = fdtd_reference(result, B)` runs the same custom current on a
larger centered cube without PML (outer walls are PEC). It reuses the first
run's spacing, time, step count and material constants. Requested B is
rounded outward by whole cells; the actual bounds are returned in bounds.
physical_bounds/physical_lengths still identify the original comparison
region. padding_cells gives the number of added cells per side. A reference
too small for the final time is rejected using simulation_time.

Duplicated FDTD documentation and old tests were removed from this subtree
during the earlier layout change. Their prior versions remain in Git
history and in a local backup outside the repository. The original sibling
`capstone_code/` is separate and does not automatically synchronize here.

### Timing, progress and operation counts

`fdtd/run_metrics.py` contains editable `print_progress`, `timed_call`,
`estimate_fdtd_flops` and `timed_solve` functions. Both entry points report
solver wall time and estimated core arithmetic; ordinary PNG/GIF export is
timed separately, with GIF frame progress. Analysis reports each domain and
the combined pair; error plotting is timed separately. Solver result metadata
contains `performance.wall_seconds` and `performance.estimated_core_flops`.
Wall time includes initialization, source and frame callbacks (including
sampling, temporary I/O and error comparison); this is not pure kernel timing.
FLOPs count core array arithmetic and H output alignment only. They exclude
source evaluation, setup, plotting and I/O; the formula and conventions are
in the function docstring. These are estimates, not hardware counter readings.
Compare time/grid/step settings alongside these totals when comparing runs.

### Spatial materials

Edit `epsilon(x, y, z)` and `mu(x, y, z)` in `fdtd/fdtd_3d.py`; both default
to 1. They accept broadcastable coordinates and return positive real scalar
or broadcastable array values. The solver samples them once on the respective
E-edge and H-face grids. PML and its interfaces must stay homogeneous.
`custom_current` is now the only example source; pulse/wire alternatives and
`USE_CUSTOM_CURRENT` were removed. The existing `err_analysis.py` timing remains
homogeneous-only and rejects nonuniform materials.

Run material checks from the repository root:
`python -B -m unittest discover -s src/tests -p 'test_material_functions.py'`.

## Dielectric bunny example

Run `python src/fdtd/fdtd_3d_complex_geometric.py` from the repository root.
Install `trimesh` and `rtree` in the same Python environment first.
Grid/time/PML/custom current are read from fdtd_3d.py; its sphere material
is replaced only for this run. Edit BUNNY_CENTER, BUNNY_SIZE and BUNNY_EPSILON
in the new file. Background epsilon=mu=1; default bunny epsilon=4.
The included closed mesh is sampled directly at native electric locations,
using binary inside/outside masks (staircase geometry, no subpixel averaging).
The source stays outside the bunny and both remain inside the physical box.
Outputs go to src/outputs/bunny: geometry preview and separate E/H PNG/GIFs.
The smooth geometry preview shows the input mesh, not the discretized material.
The solver is unchanged; coarse-grid ears and interface fields require
resolution checks before quantitative scattering claims.

## Interactive electric magnitude

Run `python src/fdtd/fdtd_3d_magnitude.py` for only the |E| interactive HTML,
using fdtd_3d.py parameters. Requires `python -m pip install plotly`. Open
src/outputs/fdtd_3d_E_magnitude.html in a WebGL-enabled browser; drag to orbit,
scroll to zoom, use the time slider or Play/Pause. It works offline.
DISPLAY_POINTS and TIME_FRAMES control visualization sampling only.
Magnitude is formed after averaging E components to common cell centers.
A fixed log1p display scale shows weak fields; ticks show actual |E|.
Values below 0.01% of the sampled space-time peak are hidden.

## Nonuniform error comparison

err_analysis.py reads epsilon/mu from fdtd_3d.py and permits interior material
variation. The PML, its interfaces, and all reference padding must share a
homogeneous background. Use deterministic coordinate-only material functions
and keep source/settings unchanged during a pair. run_simulations(B, dt=None)
selects a common CFL step from both grids. The return-time lower bound uses
c_bound=1/sqrt(epsilon_min*mu_min); extrema are sampled on native Yee grids.
Set WAVE_SPEED_BOUND to a known global bound if extrema are not resolved.
This remains a continuum estimate, not a guarantee against discrete early
boundary influence; validate the reference by enlarging it at fixed final time.
Time histories compare native fields, with no energy weighting or averaging.

## Current frequency spectrum

Run `python src/fdtd/freq.py` to save `src/outputs/current_spectrum.png`:
the signed temporal factor g(t), its FFT magnitude and cumulative spectral energy. It calls
`fdtd_3d.current_waveform(t)` directly; no spatial probe or FDTD solve is used.
Edit the source in fdtd_3d.py; edit DT, END_TIME and F_MAX in freq.py for
sampling interval, record end and displayed frequency range. DT is independent
of the solver's CFL timestep; END_TIME=None uses fdtd_3d.T_END.

The transform is `dt * rfft(g)`, retaining DC and the source's own envelope,
without doubling positive-frequency values. Frequencies are cycles per solver
time unit, not Hz/GHz; magnitudes have units g times time. Zero padding
smooths the frequency grid but does not improve the record's resolution
scale 1/T. Ensure the record includes the pulse and dt resolves its oscillations.
`current_spectrum(dt, end_time)` returns four one-dimensional arrays: times,
waveform, frequency and complex spectrum through Nyquist. For J(x,t)=F(x)g(t),
the current spectrum is F(x) times this spectrum. This shortcut assumes a
separable source. F_MAX only clips the plot; it is not a spectral cutoff.

`ENERGY_FRACTION` selects the retained fraction of resolved spectral energy
(currently 0.9999, or 99.99%). `energy_cutoff(frequency, spectrum, fraction)`
integrates `abs(spectrum)**2` with the trapezoidal rule, normalizes by the
integral over the whole computed band, and returns the cutoff and cumulative
fractions. The plot marks the cutoff and the console reports actual retention.
A zero signal has no defined relative cutoff. This does not filter the signal
or bound electromagnetic-field error. Include the full pulse and refine DT
to check aliasing; zero padding only refines frequency sampling.

The same run prints a grid-spacing estimate from the energy cutoff. Edit
`PHASE_TOL_DEG` (currently 3 degrees) and `PROPAGATION_DISTANCE` (default .325,
travel inside FDTD); materials, sampling grid and CFL come from fdtd_3d.py.
`material_speed_bounds` samples epsilon on E edges and mu on H faces over the
current computational box, using the solver's material sampler. Separate
extrema give c_min=1/sqrt(epsilon_max*mu_max) and
c_max=1/sqrt(epsilon_min*mu_min). These are conservative sampled bounds;
extrema need not occur together and features between samples can be missed.
`estimate_grid_spacing` inverts the leading-order cubic Yee dispersion
formula for axis propagation, using lambda_min=c_min/f_max and the local
Courant factor S=cfl*c_min/(sqrt(3)*c_max). It estimates the whole distance
using the slow bound, while c_max determines the 3D CFL step independently
of the FFT's DT. The printed h is a local-dispersion estimate,
not an exact phase-error bound; source/interface resolution and boundary
errors need separate checks. Running freq.py alone does not change the grid.

`fdtd_3d.py` now enables `AUTO_GRID=True`: `main()` calls `configure_grid()`
before solving. For the current cubic box of side D, the steps are:

1. FFT the active `current_waveform` and integrate spectral energy to obtain
   f_max. Read FFT/accuracy controls from freq.py; include the full pulse.
2. Sample epsilon/mu on the initial Yee grid, obtain c_min/c_max, then compute
   lambda_min=c_min/f_max and h_limit from the phase criterion above.
3. Choose N=max(initial cell counts, ceil(D/h_limit)) and use (N,N,N).
   Recheck material extrema on the proposed grid, retaining the most
   conservative bounds seen so far. Refine until the counts settle; fail
   explicitly after eight passes rather than use an unchecked grid.
4. Update NX/NY/NZ in memory and recompute PML_CELLS=ceil(PML_length/h_actual).
   The actual PML thickness is rounded upward by less than one cell, so its
   inner interface can move slightly. The outer computational box is fixed.

Set `AUTO_GRID=False` to use the saved NX/NY/NZ manually. Automatic sizing
currently requires equal box side lengths. The initial counts must resolve
small material features; spectral resolution alone does not ensure spatial
source resolution. No source filtering, full FDTD run or plotting occurs
during sizing. Only `main()` applies sizing automatically: imports and
`get_simulation_settings()` remain side-effect-free with respect to grid
selection, preserving explicit grids in analysis/convergence scripts. Other
callers can invoke `fdtd_3d.configure_grid()` before reading settings.
`current_spectrum(..., waveform_function=...)` allows the script to pass its
own active waveform without reimporting fdtd_3d under a second module name.

## Direct time-domain near-to-far field

Run `python src/fdtd/near-to-far-field.py`. It reads the saved bounds, material,
custom current, PML and T_END from fdtd_3d.py, runs FDTD once, and records
the sphere samples and a validation probe at every timestep. It does not run
the ordinary field animations. Edit GRID_N, RADIUS, N_THETA, N_PHI,
OBSERVATION_POINT and VALIDATION_POINT at the top of the file.
GRID_N=120 uses 120 cells per axis in the same box; None inherits NX,NY,NZ
from fdtd_3d.py. PML cells are recalculated from PML_length after a grid
override, and the solver selects dt from the new grid and CFL.
None for RADIUS uses the source-centered sphere rule.
H is already aligned in time by the solver; each Cartesian
component is interpolated directly from its own native Yee locations.

The calculation follows four explicit steps:

1. Record `electric` and `magnetic`, each `(Nt,Ns,3)`, on the sphere.
2. Assign latitude-patch areas
   `w_ij = RADIUS**2 * dphi * (cos(i*dtheta)-cos((i+1)*dtheta))`.
   They sum to the sphere area, including both polar caps. There are
   `Ns=N_THETA*N_PHI` samples (512 for 16 by 32), with no extra pole points.
3. Construct `Js=n cross H`, `Ms=-n cross E`, and the equivalent charge
   traces `rho=epsilon*n dot E`, `rho_m=mu*n dot H`.
4. For each sphere point y, interpolate these data and their time derivatives
   at `t-|x-y|/c`, where `c=1/sqrt(epsilon_background*mu_background)`.
   Sum the full Maxwell kernels displayed in `reconstruct_fields`.

The spacetime Green function is `delta(t-t'-r/c)/(4*pi*r)`. Its delta
function has already performed the time integral; do not multiply the
surface sum by dt. This is a direct integral of known fields, with no FFT,
modal expansion or integral-equation solve. It retains finite-distance
terms and can evaluate points outside the sphere, even beyond the FDTD box.

The source and every material contrast must be strictly inside the sphere.
The sphere and its interpolation stencils must stay in a homogeneous
physical region before PML. Native material samples are checked in a collar
one cell diagonal wide and throughout the grid exterior. The continuation
outside the FDTD box must also be that same homogeneous, nondispersive
background; grid checks cannot detect unresolved or external objects.
Zero initial fields and no incoming waves are assumed. Reconstructed
accuracy still depends on FDTD/PML, spatial interpolation, time sampling
and surface quadrature. Close-to-surface observers require more points.

The output folder is `src/outputs/near_to_far_field/`:

- `surface_history.npz`: times `(Nt,)`, E/H `(Nt,Ns,3)`, points/normals
  `(Ns,3)`, weights `(Ns,)`, geometry, exterior material constants and grid metadata;
  validation_point `(3,)` and probe_electric/probe_magnetic `(Nt,3)` when requested.
- `exterior_fields.npz`: times `(No,)`, electric/magnetic `(No,3)`, point
  and background constants. The time is the observer's time, including travel.
- `near_to_far_field.png`: signed Ex/Ey/Ez and Hx/Hy/Hz time traces.
- `sphere_samples.png`: geometry and sampling locations.
- `reconstruction_validation.npz`: same-time reconstructed and direct-probe
  E/H `(Nt,3)`, absolute vector errors, reference norms, peak-normalized
  errors `(Nt,)` and relative time-L2 errors (scalars).
- `reconstruction_error.png`: E/H peak-normalized errors above, absolute
  errors and direct FDTD norms on logarithmic axes below. The log panels show
  eight decades below the largest norm; set `log_decades=None` in the plotting
  function to see all positive values. Saved data are never clipped.

The validation point defaults to `(0.45,0.10,0.05)`. It must lie outside
the integration sphere and more than one cell inside the physical box so
its interpolation stencil stays before the PML. `record_surface` records it
in the same callback as the surface. `validate_reconstruction(surface)`
uses the original solver times, without shifting either waveform. At this
single point, for F=E or H:

```text
D_F(t) = sqrt(sum_xyz (F_rec(t) - F_probe(t))**2)
A_F(t) = sqrt(sum_xyz F_probe(t)**2)
peak_normalized_F(t) = D_F(t) / max_t A_F(t)
relative_time_l2_F = sqrt(sum_t D_F(t)**2 / sum_t A_F(t)**2)
```

The uniform dt cancels in the time-L2 ratio. These are Cartesian vector
norms at one point, not spatial norms. Zero reference norms give undefined
(NaN) relative metrics, while absolute errors remain available. This checks
consistency with numerical FDTD; shared discretization errors may cancel.
It is not a comparison with an exact solution. The separate analytic-dipole
tests validate the integral against known fields.

With `times=None`, the observation window is the recorded time interval
shifted by `(distance(point,center)-RADIUS)/c`. Values before zero source
time are zero; unknown future data are rejected. T_END controls the recorded
history, so increase it for longer exterior waveforms. A saved surface
history can be reused in `reconstruct_fields(surface, point, times=None)`
for another exterior point without another FDTD simulation. The hyphenated
filename is a runnable script; use importlib to load it as in the tests.

Run the independent analytic dipole and small FDTD checks with
`python -B -m unittest discover -s src/tests -p 'test_near_to_far_field.py' -v`.
Tests cover area weights, angular/time refinement, nonunit backgrounds,
causality, missing history, material containment and a direct FDTD probe.

### Independent analytic dipole benchmark

Run `python src/fdtd/analytic_dipole_check.py` to check the retarded surface
integral against exact fields, with **no FDTD solve or PML**. Edit the medium,
dipole moment, pulse duration, sphere radius, observer, angular counts, DT
and T_END at the top of this separate file. It calls the existing
`reconstruct_fields` function, using exact sphere histories instead of Yee
data. Importing that script can print the existing FDTD PML-length message;
it does not start a simulation or use those parameters in the benchmark.

The prescribed ideal point dipole is
`p(t) = P0*sin(pi*t/PULSE_DURATION)**4` during the pulse and zero otherwise.
P0 is the peak moment vector, not a current-density amplitude. The exact
electric and magnetic fields include near, induction and radiation terms.
This is a separate source from `fdtd_3d.custom_current`; it is not an exact
solution for that finite-volume current or for heterogeneous materials.

The observer must be outside the sphere. T_END must include
`PULSE_DURATION + (distance(POINT,CENTER) + 2*RADIUS)/c`, with
`c=1/sqrt(EPSILON*MU)`, to capture even cancellation errors in late delayed
surface contributions. The final sample is rounded outward to a multiple
of DT. Exact and reconstructed fields use identical observation times.

Outputs go to `src/outputs/analytic_dipole/`:

- `dipole_fields.png`: six signed E/H components, integral versus exact.
- `reconstruction_error.png`: peak-normalized vector errors above;
  absolute error and exact-field norms below on logarithmic axes.
- `analytic_dipole_validation.npz`: time series, error curves and parameter
  metadata. `reference_electric` and `reference_magnetic` are exact fields.

The error equations are written beside their calculation in the file.
This measures angular quadrature, numerical time differentiation and
retarded-time interpolation errors; it does not measure FDTD or PML error.
One normal run uses only the chosen sampling. To check convergence, call
`check_error(n_theta, n_phi, dt)` with successively finer sampling, or run
`python -B -m unittest discover -s src/tests -p 'test_analytic_dipole_check.py' -v`.

## Sphere-field verification: mathematical problem and phase-selected grid

Run `python src/fdtd/sphere_convergence.py`. This short, separate entry contains
the editable settings and convergence loop. It reuses sphere_error_analysis.py
for sampling, exact-field comparison, norms and plotting. There is no PML/reference
mode switch: err_analysis.py again contains only the original two-box comparison.
Its functions and manually specified grids remain intact.
The independent sphere benchmark uses uniform scalar `EPSILON`, `MU`, and
an ideal electric dipole, not the dielectric sphere or finite-volume source
currently selected in fdtd_3d.py. That distinction is necessary for a matching
analytic reference. The exact dipole formula follows
[MIT, Electrodynamic Fields of Source Singularities](https://web.mit.edu/6.013_book/www/chapter12/12.2.html).

### 1. Continuous problem and matching discrete source

In an unbounded, homogeneous, lossless medium, starting from zero fields,

\[
\varepsilon\partial_t\mathbf E=\nabla\times\mathbf H-\mathbf J,
\qquad \mu\partial_t\mathbf H=-\nabla\times\mathbf E,
\qquad c=(\varepsilon\mu)^{-1/2},
\]
\[
\mathbf p(t)=\mathbf p_0 q(t),\quad
q(t)=\sin^4(\pi t/T_p)\ (0<t<T_p),\quad q(t)=0\ \text{otherwise},
\qquad\mathbf J(\mathbf x,t)=\dot{\mathbf p}(t)\delta(\mathbf x-\mathbf x_0).
\]

The FDTD box approximates the open exterior with PML and a PEC outer wall.
For each component on its native Yee grid, the deposited current is

\[
J_{\alpha,h}^{n+1/2}(\mathbf x_i)=
\frac{p_\alpha(t_{n+1})-p_\alpha(t_n)}{\Delta t}
\underbrace{\frac1{h^3}\prod_{d=1}^3
\max\left(1-\frac{|x_{i,d}-x_{0,d}|}{h},0\right)}_{\delta_h(\mathbf x_i-\mathbf x_0)}.
\]

The source stencil is fully interior. On each staggered component grid,
`sum(delta_h)*h**3=1`, so refinement preserves the dipole moment. Time averaging
makes the accumulated current telescope to the prescribed moment. This source
regularization still contributes finite-grid error; it is not an exact point
source at finite h. The shared `dipole_current` accepts explicit source parameters.

### 2. From phase tolerance to the actual grid

The benchmark's `configure_grid()` calls the same `fdtd_3d.configure_grid`
with explicit benchmark settings and `apply=False`. It never changes the
ordinary example's source, material or grid globals. FFT sampling uses

\[
g(t)=\dot q(t)=\frac{\pi}{T_p}
\left[\sin(2\pi t/T_p)-\tfrac12\sin(4\pi t/T_p)\right],
\qquad\widehat g(f)=\int g(t)e^{-2\pi i f t}\,dt.
\]

Use the smallest resolved frequency node satisfying

\[
\frac{\int_0^{f_{\max}}|\widehat g(f)|^2\,df}
{\int_0^{f_{\rm Nyquist}}|\widehat g(f)|^2\,df}\ge\eta.
\]

`eta=freq.ENERGY_FRACTION`. Cover the entire pulse and check FFT sampling
convergence. This fraction describes current spectral energy, not radiated
field energy or a bound on field error; differentiated source terms can give
high frequencies greater importance in the field.

For cubic Yee cells, the dispersion relation is

\[
\sin^2(\omega\Delta t/2)=
\left(\frac{c\Delta t}{h}\right)^2
\sum_{d=1}^3\sin^2(k_{h,d}h/2).
\]

With \(\lambda_{\min}=c_{\min}/f_{\max}\) and
\(S=\mathrm{CFL}\,c_{\min}/(\sqrt3 c_{\max})\), the leading-order
axis-propagation estimate (largest directional factor) is

\[
|\Delta\phi|\approx\frac{\pi^3}{3}(1-S^2)
\frac{L}{\lambda_{\min}}\left(\frac{h}{\lambda_{\min}}\right)^2.
\]

Here **L=RADIUS automatically**, because the dipole is at the sphere center.
Convert `PHASE_TOL_DEG` to radians \(\phi_{\rm tol}\), then compute

\[
\boxed{h_{\rm limit}=\lambda_{\min}
\sqrt{\frac{3\phi_{\rm tol}\lambda_{\min}}{\pi^3(1-S^2)R}}},
\qquad N=\max\left(N_{\rm initial},\left\lceil\frac{2A}{h_{\rm limit}}\right\rceil\right),
\qquad h=\frac{2A}{N}\le h_{\rm limit}.
\]

The uniform benchmark has c_min=c_max=c. The shared selector also supports
sampled conservative bounds for the ordinary nonuniform example. Prints show
the cutoff, speeds, tolerance, R, h_limit, actual h, counts and PML thickness.
The solver chooses an integer step count and uses
`dt=T_END/ceil(T_END/(CFL*h/(sqrt(3)*c)))`. The phase formula uses the nominal
CFL step and a small-dispersion approximation, so it is a design estimate,
not a rigorous cap on measured phase or total E/H error.

### 3. Exact fields and sphere sampling

For \(r=|\mathbf x-\mathbf x_0|>0\), \(\mathbf n=(\mathbf x-\mathbf x_0)/r\),
evaluate every moment/derivative below at \(t_r=t-r/c\):

\[
\mathbf E_{\rm exact}=\frac1{4\pi\varepsilon}
\left[\frac{3\mathbf n(\mathbf n\cdot\mathbf p)-\mathbf p}{r^3}
+\frac{3\mathbf n(\mathbf n\cdot\dot{\mathbf p})-\dot{\mathbf p}}{cr^2}
+\frac{\mathbf n\times(\mathbf n\times\ddot{\mathbf p})}{c^2r}\right],
\]
\[
\mathbf H_{\rm exact}=\frac1{4\pi}
\left[\frac{\dot{\mathbf p}\times\mathbf n}{r^2}
+\frac{\ddot{\mathbf p}\times\mathbf n}{cr}\right].
\]

Keep all near/induction/radiation terms. The sampling sphere need not be in
the far field. `sphere_quadrature` uses latitude midpoints and equally spaced
longitude points with exact patch-area weights

\[
w_{ij}=R^2\Delta\phi[\cos(\theta_i-\Delta\theta/2)
-\cos(\theta_i+\Delta\theta/2)],\qquad\sum_{ij}w_{ij}=4\pi R^2.
\]

`trilinear` interpolates each FDTD component from its own Yee positions.
The solver supplies H aligned to the same time as E; no additional half-step
shift is applied. Exact fields enter only the error callback, never the updates.

### 4. Error curves and convergence

For F=E or H, define the area-weighted error and exact reference norm:

\[
D_F(t)=\sqrt{\sum_q w_q|\mathbf F_h(\mathbf y_q,t)-\mathbf F_{\rm exact}(\mathbf y_q,t)|^2},
\qquad A_F(t)=\sqrt{\sum_q w_q|\mathbf F_{\rm exact}(\mathbf y_q,t)|^2}.
\]
\[
e_F(t)=\frac{D_F(t)}{\max_{\tau\in[0,T_{\rm end}]}A_F(\tau)},
\qquad e_{F,\mathrm{ST}}=
\sqrt{\frac{\int_0^{T_{\rm end}}D_F(t)^2\,dt}
{\int_0^{T_{\rm end}}A_F(t)^2\,dt}}.
\]

The time integrals use trapezoidal weights. The fixed peak denominator avoids
division by instantaneous field zeros; undefined zero-reference ratios are NaN.
For Et/Ht, apply the same definitions to **n cross F** before taking norms;
these measure the equivalent-current data (Ms=-n cross E, Js=n cross H).

For convergence runs, edit settings at the top of `sphere_convergence.py`.
The entry passes them to the shared sphere routines. `PHASE_TOL_DEG=None`
reads freq.py's current tolerance. `REFINEMENT_FACTORS=(1,1.125,1.25,1.375,1.5,1.625,1.75)`
runs seven grids with `N=2*ceil(factor*N0/2)`, rounding UP to an even count;
set `(1.0,)` for one solve. The shared phase estimate supplies N0, which can
be odd; both the printed counts and actual solves use the even rounding.
Actual `h=2*A/N` is therefore no larger than the phase-selected limit.
Factors that produce duplicate even counts are rejected before any solve.
Compare at the same sphere points
and physical observation interval. N_THETA/N_PHI control quadrature, not FDTD h;
refine them separately to check convergence of the measured surface norm.

Results go to `src/outputs/sphere_verification/`: `sphere_N*.npz`, matching
CSV norm histories, `sphere_error.png` (E,H,Et,Ht), and `sphere_convergence.png`
when multiple refinements are requested. `sphere_convergence.csv` records
N, h, dt, four relative space-time errors and adjacent observed orders
`p=log(e_previous/e_current)/log(h_previous/h_current)`; the first row has NaN
orders. Each run prints the newly measured orders. The dashed h^2 line is a guide,
not an assumed measured order. Refinement also changes the time step and
slightly moves the PML interface through cell rounding. These errors include
source deposition, numerical propagation, PML and extraction interpolation.
Odd/even N changes the centered dipole's position relative to staggered nodes
and hence its deposition stencil. The sweep now uses only even N to keep this
alignment consistent. This does not guarantee monotone errors: any negative
adjacent slopes remain reported. Check quadrature sensitivity as well;
individual slopes must not be treated as a universal method order.
Moving PML farther away at fixed h/dt is a separate boundary-sensitivity test.
No error here certifies the dielectric-sphere/custom-current experiment.

### FDTD surface data versus the analytic dipole

Run **`python src/fdtd/fdtd_dipole_check.py --spatial-study`** for spatial refinement of the complete chain:
actual Yee FDTD -> native-grid interpolation onto a sphere -> existing
retarded integral -> exact electric-dipole fields at the observation point.
This script runs one FDTD solve per Yee grid. The selected base count and
`REFINEMENT_CELL_OFFSETS` determine the cells per axis, N.
`REFINEMENT_N_THETA` and `REFINEMENT_N_PHI` control the fixed angular sampling.
`BOX_HALF_WIDTH` fixes the computational box and `h=2*BOX_HALF_WIDTH/N`.
The timestep follows CFL and reaches T_END exactly.
The source, medium and grid are independent of the normal fdtd_3d setup.
The `FDTD: ...` and `PML length=...` lines describe this benchmark's actual grid.

Running `python src/fdtd/fdtd_dipole_check.py` directly selects the angular study.
On every Yee grid the same field update supplies all three samplings in
`ANGULAR_SAMPLINGS = (64, 128, 256)`. Each is interpolated at its own
sphere points. Under `src/outputs/fdtd_dipole/dipole_angular_sweep_cpml/`,
`surfaces/N<N>/` contains one NPZ per sampling with full Cartesian E and H
of shape `(number_of_times, N_theta*N_phi, 3)`. Rerunning the command reuses
completed, matching sets. The default run stops after saving sphere histories.
The separate plotting entry compares angular samplings at the largest selected N.
`sphere_exact_N<N>.pdf` shows the area-weighted surface norms over time and
the relative space-time errors of E, H and their tangential components. Each
sampling is compared with the exact dipole at its own points and saved times.
The matching CSV stores error fractions; the figure shows percentages.
`angular_errors.csv` stores the relative time-L2 errors as fractions.

To regenerate the figures for the completed run, execute
`python src/fdtd/plot_dipole_observer_sweep.py` from the repository root.
It reads the recording entry's `dipole_angular_sweep_<method>/surfaces/N*/` under `src/outputs/fdtd_dipole/`,
compares the Yee grids at fixed 128 by 128 sampling, and compares all three
sphere samplings at the finest N. The PDFs, PNGs, and error/order tables go in
the selected study's `observer_plots/` folder. Use `--input-dir` or set `DATA_DIR` to select the older `far_grid_refinement` study. The pulse/tail plots use direction 1
at every distance; set `PULSE_DIRECTIONS = None` in the plotting file for all nine.
Matching observer waveforms are reused on subsequent runs. To plot another saved
study, pass its directory with `--input-dir`.

Set `SELECTED_N = (128, 208, 272)` at the top of the plotting file or pass
`--grids 128 208 272`. The command line overrides the file setting.
`None` uses all saved grids. A selection gets its own output directory,
for example `observer_plots/N128_208_272/`. Spatial orders use the
selected grids; the distance and angular plots use the largest selected N.
For a single grid, an order estimate is unavailable.

The same ideal point-dipole moment supplies both numerical current and exact
reference fields. On each electric component's own staggered grid:

```text
delta_h(x) = product_d max(1 - abs(x_d-CENTER_d)/h, 0) / h**3
J_alpha(x, t_(n+1/2)) = delta_h(x) * (p_alpha(t_(n+1))-p_alpha(t_n))/dt
sum_grid delta_h * h**3 = 1
```

The spatial weights also preserve the source centroid. The temporal average
preserves the prescribed moment at integer times and leaves zero net source
polarization after the pulse. At finite h this spreads the singular point
source over nearby edges; its support shrinks under refinement. Comparing
to the continuum ideal dipole therefore includes source-deposition error.
This is a new benchmark current; it does not replace fdtd_3d.custom_current.
For background on weighted point-source deposition and integrated sources,
see [Meep's grid description](https://meep.readthedocs.io/en/master/Introduction/#the-illusion-of-continuity)
and [source-current definition](https://meep.readthedocs.io/en/stable/FAQ/#how-is-the-source-current-defined).

The benchmark compares three quantities against exact fields at identical
times, without fitted amplitude or time shifts:

1. FDTD E/H over the sphere, using area-weighted surface L2 norms.
2. Direct FDTD E/H at POINT, using Cartesian vector norms.
3. Reconstructed E/H at POINT, using the same Cartesian vector norms.

Each peak-normalized curve uses `D(t)/max_t A(t)`, and the printed time-L2
ratio is `sqrt(sum_t D(t)**2 / sum_t A(t)**2)`. Sphere and point norms are
kept separate. Zero-reference relative errors are NaN. Actual solver fields
feed the integral; analytic values only supply error references. The solver
already aligns H to E time. Surface interpolation retains each component's
native edge/face grid and does not first average to cell centers.

Outputs in `src/outputs/fdtd_dipole/`:

- `fdtd_dipole_error.png`: surface errors above, direct/reconstructed point
  errors below, all against the exact solution.
- `dipole_fields.png`: all six signed components: exact, direct FDTD and integral.
- `reconstruction_error.png`: reconstructed errors plus absolute-error/exact
  norms on log axes, so late weak-field errors remain inspectable.
- `fdtd_dipole_validation.npz`: point histories, surface error/norm histories,
  all three sets of metrics, and actual grid/material/source/PML metadata.

`record_fdtd(...)` returns the FDTD sphere histories if they are needed for
further processing; full 3D time histories are not stored. `run_check(...)`
returns the comparison arrays and metrics without retaining those histories.
Use `run_check(grid_n=..., n_theta=..., n_phi=...)` for refinement. To check
boundary sensitivity at unchanged h and dt, increase half_width and grid_n
proportionally by whole-cell padding and pass the original step count as
`time_steps`. Keep source, sphere, POINT, duration and PML thickness fixed.
PML effects are included in the reported error, not assumed to vanish.

Run `python -B -m unittest discover -s src/tests -p 'test_fdtd_dipole_check.py' -v`
for source normalization/centroid and time-integral checks, grid convergence,
expanded-domain comparison, and a check that altering the analytic reference
does not alter the evolved FDTD fields. These are benchmark validations in
a homogeneous medium, not a universal proof for all solver configurations.

## Time-domain spherical-harmonic dipole check

Run `python src/fdtd/spherical_dipole_check.py`. This independent benchmark
uses the same analytic dipole as analytic_dipole_check.py: exact sphere E/H
are projected onto real spherical harmonics, propagated radially as outgoing
Maxwell modes, and compared with exact fields at POINT. It uses causal ODEs
and a delay, retaining near-field terms. It does not run FDTD or the existing
Green-function surface sum, and does not FFT the time history. SciPy >=1.15
is required for sph_harm_y; this implementation was checked with SciPy 1.17.1.

Edit L_MAX, N_THETA/N_PHI, DT, RADIUS, POINT and source/material parameters
at the top. The centered dipole needs only l=1. SOURCE_OFFSET moves it within
the sphere; nonzero offsets generally require higher orders. N_THETA/N_PHI
control the numerical angular projection, while L_MAX controls truncation;
these are different errors. T_END is the sphere recording end. Observation
times are shifted by (distance-RADIUS)/c, so distant arrival is automatic.

`project_surface(surface, l_max)` accepts the existing sphere-history format,
with Cartesian E/H (Nt,Ns,3), aligned times, normals and physical area weights.
It computes radial E/H coefficients (Nt,L_MAX*(L_MAX+2)).
`reconstruct_fields(modes, point, times=None)` uses only these coefficients;
Maxwell supplies both tangential components. The exterior must be homogeneous,
source-free and outgoing; initial fields and net enclosed charge must be zero.
The radial coefficients uniquely determine that exterior solution. Tangential
FDTD trace errors are not independently fitted; no FDTD-coupled validation of
this new path has been performed yet. High-order conditioning is not addressed.

Outputs in `src/outputs/spherical_dipole/`: dipole_fields.png (six signed
components), reconstruction_error.png (peak-normalized and absolute errors),
and spherical_dipole_validation.npz (fields, mode histories, settings and errors).
Plotting remains in plot_fields.py; its optional method_label defaults to the
previous Integral legend. The new run labels its curve Spherical.

Run `python -B -m unittest discover -s src/tests -p 'test_spherical_dipole_check.py' -v`
for basis orthogonality, nonunit media, electric/magnetic polarizations, polar
observer directions, angular/time refinement, displaced-source truncation and
time-coverage checks. Centered-dipole success alone does not test higher modes.


## Variable-dielectric sphere self-convergence

Run from the repository root in the sci environment:

```sh
python src/fdtd/nonuniform_sphere_convergence.py --plan-only
python src/fdtd/nonuniform_sphere_convergence.py
python src/fdtd/nonuniform_sphere_convergence.py --plot-only
```

Edit the Run settings at the top of this file, then click Run. The default `T_END = "auto"` uses
the pulse duration plus (extraction radius + source radius) / slowest speed
plus the optional `TAIL_TIME`. This estimates a straight-path window for the
direct pulse. Multiply scattered signals can arrive later. A numeric `T_END`
sets the duration explicitly and `None` inherits `fdtd_3d.T_END`. The solver records every time step
from zero through the selected end time. Optional `MAX_DT` caps the time
step within the CFL limit. The default material is the donut and the
Gaussian widths are 0 and 0.01.
Both cases use radius 0.48. `MESH_LEVELS` (at least 3; `--levels` for a single
material) and `REFINEMENT_RATIO` set the number of meshes and their target ratio.
With more than three meshes the CSV columns are `relative_D_1_2`, `relative_D_2_3`, ...
Use `--plan-only` first: it prints the meshes and the uncompressed E/H volume. The shared
base count is the larger of the two automatic estimates, rounded up to even.
The default preview and replay select that same pair. Each uses the
source, material parameters, domain and absorber in
`fdtd_3d.py` and the spectral and phase settings in `freq.py`. Each solve
records full E and H at every time on three angular grids (64, 128 and 256
points per angular coordinate). Choose a single case with
`--materials graded_ellipsoid`, change the physical smoothing width with
`--sigma 0.01`, or run the sharp-interface control with `--sigma 0`.
Use the same case and sigma when selecting saved data for `--plot-only`.
The original single-sampling workflow is available with `--n-theta 48 --n-phi 48`.

Each material study saves a 3D preview beside its `study.json` before time
stepping. The two panels show the raw permittivity and the permittivity used
by the solver, sampled on the same base-grid Ex edges. To preview the current
`fdtd_3d.py` settings on their own, run `python src/fdtd/plot_gaussian_epsilon.py`.
The standalone preview uses the current material, smoothing width and Yee grid
and saves PNG/PDF under `src/outputs/gaussian_epsilon/`.
For a graded dielectric ring, use `--materials donut` in the study or
`--shape donut` in the preview. The contrast decreases quadratically with
distance from the tube centerline, reaching half the centerline contrast
just inside the interface. Its major radius and tube radius are
two thirds and one third of `SPHERE_RADIUS`, respectively.

The planner rounds the base counts up to even values. For a successive
refinement factor r (default 1.2, adjustable with `--refinement-ratio`),
the four inner counts target M0, r*M0, r²*M0 and r³*M0 and round up to even counts.
Use `--levels 3` for a three-grid material study. Set `--base-cells 192` in
both donut runs to keep their spacings identical. With `--refinement-ratio 1.2`
that explicit base gives 192, 234, 280 and 334 total cells per axis.
The physical region and extraction sphere stay fixed across the grids. PML
extends to whole cells with thickness at least the original value; outer PEC
walls may move by less than one refined cell relative to the base walls.
Actual total cell counts, spacings, bounds and PML thicknesses are printed and
saved. They need not be exact multiples of the base total count.

All levels use the same timestep satisfying the finest CFL limit, including
material speed checks on every mesh. This measures spatial self-convergence at
fixed dt with identical sampling times and no temporal interpolation. Sphere
center follows the source. Use `--radius` to prescribe a common safe radius.

All adjacent differences use the finest field's space-time norm as their common denominator.
The sphere_difference plot shows peak-normalized differences versus time. The
separate sphere_order plot compares measured space-time differences with a dashed
second-order slope guide against the coarser spacing of each pair. The guide
scales as h squared and is offset vertically for visibility. No order is fitted.
Each angular output folder also stores `convergence_data_<setup>_<meshes>.npz` with the actual
mesh counts, spacings, times, labeled metrics and all plotted time curves. Common time
error is not estimated; interface/source errors and changing discrete PML
absorption can affect the observed rate. No total-error guarantee is made.

The extraction radius now has an enforced geometry collar. With source center
c, set b=max(CUSTOM_RADIUS, norm(SPHERE_CENTER-c)+SPHERE_RADIUS+reach),
where reach is the maximum distance to a Gaussian stencil corner. Set delta equal
to the largest mesh cell diagonal, and d the nearest physical-wall distance.
Require b+delta<R<d-delta. RADIUS=None chooses R=(b+d)/2; invalid manual radii
or no available gap abort before solving. All grids use this same radius.
The existing near-to-far native-material checker additionally requires epsilon
and mu to be constant in the sphere collar and sampled exterior on all levels.
This catches resolved extra material outside the declared sphere; arbitrary
unresolved features still require correct geometry metadata and resolution.
Saved NPZ records include enclosed_radius/stencil_collar/radius_min/radius_max.
The phase planner continues using freq.py's configured propagation distance;
the geometry collar is a separate interpolation safeguard, not a phase bound.

The one-click study writes under
`src/outputs/nonuniform_sphere_convergence/donut_4levels/donut/sigma_<width>/`.
New setups get a `run_N<base>_eps<value>_<hash>/` subdirectory. The hash covers
the complete archived configuration. A matching older setup resumes in its
original directory. Plot-only mode replays the latest matching completed setup for the requested
material, smoothing width and angular grids. Each `surfaces/N*/` folder
contains one compressed NPZ per angular grid,
for example `sphere_donut_eps5_sigma0.01_R0.48_J0_0_1_cpml_T2_theta128_phi128_N192.npz`.
The name records the material, prescribed material permittivity parameter,
smoothing width, extraction radius, configured current direction, absorber,
end time, angular counts and Yee mesh. Replay reads the archived settings
and also accepts the earlier `sphere_N192_theta128_phi128.npz` naming.
The archives store E and H as (time, point, xyz), times, sphere points, normals,
area weights and the grid and material setup. Completed meshes are reused on
restart. The `theta*_phi*/` folders contain `convergence_<setup>_<meshes>.csv` and the
`sphere_difference`, `sphere_order`, `convergence_comparison` and `tangential_map_N*_N*` plots (PDF and PNG).
The map uses the two finest Yee grids at the peak of the fine-grid surface
norm of tangential E. Its title gives the recorded polar and azimuthal sample counts.
Open `latest/theta256_phi256/tangential_map.png` or the matching PDF under the
material and smoothing-width folder for the current figure. A successful study or
replot replaces these files in place. Each angular sampling has its own folder.

To rebuild the Chapter 6 presentation figures, run
`python src/fdtd/plot_dipole_chapter6.py` or
`python src/fdtd/plot_dipole_observer_sweep.py --chapter6`.
The chapter script uses `SELECTED_N` from `dipole_observer_sweep.py`.
Edit `DISTANCES` and the one-based `DIRECTION` in the chapter script to change
the observer comparison. The sphere plot uses relative area- and time-integrated
vector errors and a second-order slope guide. Observer orders use full-vector
time-L2 errors. The chapter includes the sphere convergence, observer convergence,
and two pulse-error figures.
PNG and PDF figures are written to `src/outputs/presentation/chapter6/`.
