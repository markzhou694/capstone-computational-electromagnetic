# Shared project status

Last reviewed: **2026-12-05**. Humans: **Xiaodi Zhou and Guanlin Wang**.

## Five-level variable-dielectric refinement (2026-12-05)

The material study now accepts any mesh count of at least three. The working-tree
Run settings select 5 meshes at target ratio 1.15 with 32, 64, 128 and 256 points
per angular coordinate (256 kept at Xiaodi's choice). `--plan-only` gives 226, 264,
302, 346 and 400 cells per axis, 908 common steps and 17.68 GiB of uncompressed E/H
per smoothing width, about 35 GiB for both, against roughly 30 GiB of free disk. Implemented and
tested on small grids; the production five-level run has not started.

## Variable-dielectric surface refinement (2026-12-04)

Running `src/fdtd/nonuniform_sphere_convergence.py` without flags selects the
raw and smoothed donut pair at extraction radius 0.48. Each of the four Yee meshes records
full E/H histories on 64×64, 128×128 and 256×256 sphere grids in one solve.
The two widths share the larger automatically planned base count (rounded
up to even) and a refinement ratio of 1.2. Completed meshes are reusable,
and `--plot-only` rebuilds the spherical field comparisons from disk.
The production configuration passed the planner. Smaller end-to-end runs
verified recording, restart and recovery of the tangential-field differences.
Each material case saves its raw and solver-selected permittivity on the base
Ex grid beside its setup. The standalone Gaussian preview follows the active
FDTD configuration.

## Dielectric face geometry (2026-12-04)

The active selection in `src/fdtd/fdtd_3d.py` is the graded ellipsoid.
The optional `donut` case places a graded dielectric ring around the z axis.
The optional ghost face has eye and mouth openings parallel to the y axis. The solid
tongue connects to the lower lip. The material preview uses the same raw
permittivity and Gaussian smoothing as the solver.

## Dipole verification at five distances (2026-12-04)

The N=272 sphere comparison now labels the analytical reference as
"Analytical dipole". The lower panels explicitly zoom the error axes and label
each full/tangential error percentage. The analytical norm displayed above
uses 256 by 256 surface quadrature; every error uses the analytical fields
at its own sampling points. Replaying the saved archives left all CSV values
exactly unchanged. Three focused tests passed; the PNG was visually checked.

The dipole entry point runs one solve per mesh and evaluates the same nine
directions at source distances 0.5, 1, 5, 10, and 100. The saved CPML
grids in `far_grid_refinement/surfaces` have 128, 144, 160, 184, 208, 232,
256, and 272 cells per axis. The spatial comparison uses 128 by 128 sphere points.
Run `python src/fdtd/dipole_observer_sweep.py` to reconstruct the observers
from disk. It selects that angular sampling from the nested mesh directories
in `far_grid_refinement/surfaces`. Historical flat archives are also supported.

Run `python src/fdtd/fdtd_dipole_check.py --spatial-study` from the repository root in the
sci environment. The fixed-angular CPML study writes sphere histories, observer
histories, `errors.csv`, `orders.csv`, and figures under
`src/outputs/fdtd_dipole/dipole_distance_sweep_cpml/`.
Chapter 6 describes this as a planned run. Its existing tables and figures
document the previous PML experiment.

The CPML angular study records 64 by 64, 128 by 128, and 256 by 256 sphere
points during the same solve at each of the eight Yee grid sizes. Run
`python src/fdtd/fdtd_dipole_check.py --angular-study`. Each completed mesh
has three reusable sphere archives under `dipole_angular_sweep_cpml/surfaces/`.
Running the file without flags now selects the angular study. It compares
the three samplings at the largest N for the same 45 observers. N=128,144,160,184
were completed before the initial handoff. The finished study now resides in
`src/outputs/fdtd_dipole/far_grid_refinement/surfaces/` with all 24 archives,
up to N=272. Run `python src/fdtd/plot_dipole_observer_sweep.py` to generate
the spatial, angular and pulse figures in the adjacent `observer_plots/` directory.
Use `--grids 128 208 272` or set `SELECTED_N` in the plotting file to compare
a subset. The three-grid results are in `observer_plots/N128_208_272/`.

## Gaussian smoothing and sphere convergence (2026-12-04)

Use the same radius-0.3 dielectric sphere (permittivity 1.5 inside and 1
outside) with two physical Gaussian widths, 0 and 0.01. Within each case,
compare the fields on the same extraction sphere as the Yee grid is refined.
The completed 0.01 case is in `src/outputs/nonuniform_sphere_convergence/sigma_0.01/`.
On its three grids, the tangential E differences decrease from 0.297% to
0.178% and the tangential H differences from 0.305% to 0.182%. These are
relative space-time differences between successive grids.

For the original sphere control, select `MATERIAL_SHAPE = "sphere"` and
`SPHERE_EPSILON = 1.5` in `fdtd_3d.py` and use the grid and source settings
from the archived smooth run. From the repository root in the sci environment:

```sh
python src/fdtd/nonuniform_sphere_convergence.py \
  --sigma 0 --radius 0.4829593918243516 --n-theta 48 --n-phi 48 \
  --refinement-ratio 1.25 --output-dir src/outputs/nonuniform_sphere_convergence/paired_cpml/sharp
```

The control's mesh plan matches all three archived smooth grids
(`192^3`, `244^3`, `304^3`, including CPML), the sphere points and
weights, and all 554 sample times on [0, 2]. The sharp run is pending.
The regenerated smooth figures are in `paired_cpml/smooth_figures/`
under the same nonuniform output directory.

## Selectable CPML implementation (2026-12-04)

Xiaodi authorized retaining the existing Jin PML and implementing CPML as
the default absorbing method. Implemented layer-only derivative memories, nonmutating H output alignment,
explicit method selection, and saved boundary metadata. All 74 tests passed;
the explicit legacy PML was bitwise identical to the pre-change solver.
The matched-domain probe errors were 0.06676% for CPML, 0.02245% for the
original PML, and 25.96% for PEC; this case does not favor CPML over PML.
See docs/CPML.md and src/outputs/cpml_validation/summary.json.
Production histories and report figures are unchanged. Work is local and unpublished.
Plot labels now follow the recorded PML/CPML method for field exports and
comparison figures; saved observer plots support `--pml-type` filtering.
Historical records remain labeled with their original method.

## Chapter 6 multiple-observer report (2026-12-03)

The active Chapter 6 and its docs mirror now describe four distances and nine
common directions on N128/N256/N384. Three main figures summarize convergence,
distance dependence, and the closest-point pulse/tail errors. A bordered table
lists all 72 measured E/H orders; five nonmonotone cases are marked. Exact
peak normalization and the least-squares order fit are stated explicitly.
Desktop and local compilation passed, displayed orders were checked against
saved CSVs, and rendered Chapter 6 pages were inspected. The existing active
PROJECT_SUMMARY.pdf was refreshed. This update is local and not yet published.

## Observer distance comparison (2026-12-03)

Xiaodi requested reusing the completed 128/256/384-cell sphere records
at several distances and angles. Codex added the local entry point
`src/fdtd/dipole_observer_sweep.py`, with editable distances and directions.
The initial comparison uses distances 0.45, 1, 5, and 100*sqrt(3), along
the same nine directions as the dipole test. It evaluates the full
finite-distance field, saves observer waveforms and error/order tables,
and plots errors against N and distance. All 108 production reconstructions
are complete under `src/outputs/fdtd_dipole/observer_distance_sweep/`.
Independently checked all 216 field error norms, 72 fitted orders, and
27 matches with the existing far-distance results. An exact-sphere regression
also passed, and both exported figures were visually inspected.
At N384 and distance 0.45, all E/H errors are about 0.03--0.05 percent.
Direction 6 is not monotone with grid refinement in five field/distance
cases, so uniform second-order convergence is not established.
The replay leaves the original archives and solver unchanged.
Plotting is now in `src/fdtd/plot_dipole_observer_sweep.py`; run it directly
to redraw both figures from saved observer results without reconstruction.
It also draws pulse/tail errors separately for every distance under
`pulse_errors/`, fixing direction (1,1,1) by default. Set PULSE_DIRECTIONS
to None for all saved directions. At each observer the three meshes share
the exact E/H peaks sampled on the finest time grid; denominators are saved
in pulse_errors/normalization.csv.

## Reusable dipole sphere histories (2026-12-03)

New runs of `src/fdtd/fdtd_dipole_check.py` save one compressed sphere
history per grid in `src/outputs/fdtd_dipole/far_grid_refinement/surfaces/`.
Files such as `sphere_N128_theta128_phi128.npz` contain coordinates,
normals, weights, aligned E/H histories, times, and source/medium/grid metadata.
They are written after each solve, before exterior reconstruction.

Pass saved files with `--surface-files file1.npz file2.npz file3.npz` and
optionally `--output-dir folder` to reconstruct again without an FDTD solve.
Analytic comparisons use the source and medium recorded in each file.
The saving change applies to newly started processes.

## Latest code and report publication (2026-12-03)

The latest saved code and report were published in commit a15593c under
Xiaodi's explicit authorization. The editable report
is in `docs/PROJECT_SUMMARY.tex`, with sections, figures, and supporting CSVs
in `docs/project_summary_sections/` and `docs/project_summary_assets/`.
It includes the completed 128/208/288-cell dipole comparison with 128 by 128
sphere samples and nine observation directions.

The current dipole script uses 128/256/384 cells and 128 by 128 sphere samples.
That separate run has now produced all three sphere archives and observer outputs.
The default direction plot includes all observers, uses N on its horizontal
axis, and labels normalized direction coordinates.

Also included are the 3D Gaussian-material comparison script, clearer
nonuniform sphere plot parameters, and the corresponding regression tests.
The active simulation is left running during Git publication.

## Nonuniform sampling-sphere comparison (2026-12-03)

The current comparison uses sphere traces on three Yee grids. Run
`src/fdtd/nonuniform_sphere_convergence.py` with optional `--sigma`,
`--n-theta`, `--n-phi`, and `--refinement-ratio`. Smoothed runs save their
angular resolution and physical smoothing width under a width-specific directory.

## Nonuniform exterior refinement (2026-12-03)

Run `src/fdtd/nonuniform_sphere_convergence.py --exterior` to compare the
reconstructed fields at three observers. The optional `--sigma` overrides
the physical Gaussian width from fdtd_3d for this run. Three reduced grids
were verified locally. Production-resolution exterior comparisons are pending.

## Extraction sphere placement diagram (2026-11-30)

`src/fdtd/near-to-far-field.py --show-sphere` exports the sphere placement
schematic through `show_the_sphere()`. The 3D cutaway and radial distances
illustrate material padding, stencil clearance, the PML boundary, the optional
probe cap, and the midpoint rule. The diagram uses illustrative lengths and
can be generated independently of the simulation or saved data.

## Yee interpolation illustration (2026-11-30)

`src/scripts/plot_yee_ex_interpolation.py` draws a local h=1 example showing
four Ex edge samples in one Yee cell and the four additional samples in its
neighbor used by the existing `field_extraction.trilinear` function. PNG/SVG
and a numerical-check JSON are saved in `src/outputs/yee_interpolation/`.
The actual helper reproduces Ex=x at the illustrated point and a multiaffine
field at five probes. This is an interpolation illustration, not an FDTD run.

## Author-supplied introduction edited

Section1.1 now follows Xiaodi's supplied prose: whole-space vacuum background,
bounded dielectric inclusion, normalized mu=1, full Maxwell/constitutive system,
zero initial fields, localized separable causal current, and interface conditions.
Clarified finite-band idealization of material properties, initial versus later
charge, no-free-sheet assumption and outgoing exterior. Other draft sections
remain open. Source citations checked in primary Meep documentation. Nine-page
PDF and portable ZIP independently compile with identical text and clean logs.
No solver or numerical-data change.

## Clean working draft and complete Maxwell formulation

Supersedes the annotated scaffold below. Removed all visible writing/proof
instructions and long source comments. The model now states all four Maxwell
equations, D=epsilon E and B=mu H, the mu=1 reduced system, continuity, initial
data, material-interface conditions and outgoing exterior/finite-wall assumptions.
The draft retains section headings, core equations and unchanged numerical
figures/tables; authors write remaining prose and discussion. Only brief source
comments mark derivations. Eight-page PDF inspected; independent ZIP build
matches, with clean logs. No solver or saved numerical-data changes.

## Author-written report scaffold

The active PROJECT_SUMMARY is now an eight-page author writing template, not a
completed report. Numbered section files retain the direct-workflow scope and
mu=1 assumptions. WRITE/SHOW/CHECK-CITE annotations leave prose and short
arguments to the authors. P1--P6 cover FFT separation, grid estimate, one Yee
update, equivalent-current signs, delay/patch quadrature and self-convergence.
PML and full dipole/potential formulas are citation tasks, not full derivations.
Saved figures/tables are unchanged; interpretation is left to the authors.
Previous complete PDF/source preserved as PROJECT_REFERENCE_DRAFT.pdf and
PROJECT_REFERENCE_DRAFT_LATEX.zip. Local and independent ZIP builds match,
all pages visually checked. No solver, data, Overleaf-account or numerical run changes.

## Direct-workflow report and Overleaf sections

The current report has eight pages including a clickable contents page, with
constant normalized mu(x)=1 and variable epsilon(x); the exterior uses epsilon_b.
Spherical-mode exposition/results are deferred from this report; existing modal
code and data remain intact. Eleven files in docs/project_summary_sections/
organize the main TeX into model, grid, Yee/PML, extraction, direct integration,
verification, homogeneous/nonuniform results, scope and references. Standard
numbered section/subsection commands and labels support navigation and editing.
PDF and complete source ZIP compiled and checked locally, including an independent
extracted-ZIP build. No Overleaf account upload or FDTD run was performed.

## Concise project report

PROJECT_SUMMARY.pdf now has seven pages instead of 22. Main equations, independent
verification and numerical limitations remain; PML is one paragraph citing Jin.
Added the latest completed 136/204/306 nonuniform summary as a separate frozen
snapshot. Spherical-mode exposition explains projection, propagation and vector
reconstruction; its saved evidence still uses exact sphere input, not FDTD input.
PDF rendered/inspected, warning-free build, independent ZIP compile with identical
extracted text, and both evidence manifests checked. No FDTD rerun or solver edit.
The previous report-revision descriptions below are historical.

## Latest nonuniform results and grid-labeled plots

The completed saved run uses total cells136^3/204^3/306^3, refinement ratio1.5,
common558 steps, sphere radius0.4441176471 and dielectric epsilon1.5.
Observed p for E/H/Et/Ht:1.77146/1.74988/1.76068/1.73974. Medium-fine relative
space-time differences are0.31002/0.40631/0.38277/0.40435 percent; these are
self-differences, not measured exact errors. Both plot pairs now display actual
saved grid counts and explicitly include PML cells. Plot API accepts counts
from results, not mutable settings. Recomputed metrics match saved CSV; geometry
and common times checked; real plots visually inspected; existing mocked output
test passed. No FDTD rerun, material smoothing implementation or report rewrite.
Current material assignment remains binary native-Yee sampling (staircasing).
Earlier ratio1.25 descriptions below record prior configurations.

## Shared-problem sphere self-convergence — gentle refinement implemented

`src/fdtd/nonuniform_sphere_convergence.py` reads fdtd_3d settings and invokes
configure_grid(apply=False). REFINEMENT_RATIO=1.25 now replaces doubling;
interior counts round up to even values. Physical bounds/sphere stay fixed;
whole-cell PML padding can move the outer PEC wall by less than one fine cell.
Actual grids/bounds are printed and saved. One common timestep satisfies all
three CFL limits and gives identical recording times. Observed order uses the
actual unequal spacing ratios; Richardson estimates concern spatial error at
fixed dt, not total temporal/PML error. No physical settings changed on disk.

Four targeted tests passed including shared planner forwarding, PML geometry,
common times, native sampling, unequal-ratio known orders and output pipeline.
Three actual one-step smoke solves passed using temporary N24/32/38 grids and
eps contrast1.2. No production sweep or measured convergence result is claimed.

Console progress now shows grid1/3 through3/3, a bar, step count, percentage,
elapsed stepping time and ETA. Updates are throttled to0.5s; initialization is
announced separately. A real one-step run with/without the callback produced
identical E/H/times. No full experiment was rerun.

### Extraction-sphere clearance enforced

The convergence entry now automatically encloses source and declared material
geometry with a coarse-cell-diagonal collar, and leaves the same collar before
PML. Invalid manual radii/no feasible gap fail before FDTD. Native epsilon/mu
samples throughout the collar/exterior are checked on every mesh using the
existing exterior_materials helper. Six targeted tests passed, including all
six Yee component interpolation corners on three meshes, unsafe/manual/no-gap
cases, offset material and an unreported external inclusion.

Current live preflight (eps sphere1.5, energy99%, phase1deg) gives N136/170/216,
allowed radius (0.32547134,0.56276396), selected R0.44411765. No FDTD rerun.
The earlier saved sweep at R0.31911765 remains unchanged; its coarse interpolation
crossed the interface. This fixes that geometry issue without claiming restored
second-order convergence. Shared source/material/phase parameters unchanged.

## Mathematical project summary — LaTeX and PDF delivered

### Familiar notation revision (current PDF: 22 pages)

At the user's request, the report now starts surface equivalence from Schneider's
boundary conditions and uses textbook A/F/Phi potentials with correct material
factors. Removed U[f], the custom wave-operator shorthand, A_J/A_M and the
abstract error-map identity. Relative L2 errors and quadrature are written
explicitly; grid symbols follow CFL, f_max and Delta phi_tol. Supplied course
notes Sections8–10 are cited with their opposite phasor convention explained.
Spherical-mode propagation is labeled an additional derivation, not a course
quotation. Jin's PML formulation is retained.

Validation: 22-page warning-free PDF, rendered page review, independent three-pass
ZIP compilation with identical extracted text, frozen archive bytes unchanged.
Explicit Maxwell kernels and dipole derivation compared unchanged to prior TeX.
No solver edits or FDTD rerun; no publication. Remote fetch failed DNS.


Added `docs/PROJECT_SUMMARY.tex`, the compiled PDF, a portable
`PROJECT_SUMMARY_LATEX.zip`, build README and report-specific figure/data assets.
The prior dated progress draft is unchanged. Concise English narrative is paired
with explicit derivations of Yee updates/PML recurrence, surface equivalence,
retarded Maxwell kernels, sphere quadrature, dipole fields/source deposition,
spectral-energy selection, 3D dispersion-based grid sizing and spherical modes.

During this task the active saved sphere sweep was observed as
N=48,54,60,66,72,78,84 with phase tolerance10 degrees and CFL=.95. This supersedes
the preceding presentation snapshot for the report; authorship of the intervening
settings/results change is unknown. The report freezes those records and keeps
the earlier N120 observer benchmark separate. No simulations were rerun.

Validation: matching CSV/NPZ values and frozen hashes; observer percentages;
five existing analytic/modal checks with FDTD forbidden; warning-free two-pass
LaTeX build; rendered page inspection including mathematical glyphs; independent
compilation of the ZIP with identical extracted text on all17 pages. Preparation
script: `src/scripts/prepare_project_summary.py`. Git fetch failed DNS; the report
describes local evidence only. No publication or solver-code modifications.

### Textbook PML exposition revision

Section 2.3 now follows Jin (2010), section 8.5.3, printed pp. 323–327:
matched tensors, auxiliary D/B, explicitly centered B/H/D/E recurrences,
zero-loss Yee limit, code coefficient scaling and polynomial-loss design.
The existing solver already implements this formulation; solver and saved data
were not changed. Checked the book equations against `_pml_step` in three
backgrounds, both field branches and all cyclic components; maximum difference
8.88e-16, including zero-loss checks. This checks algebra, not PML reflection.
Revised PDF is 20 pages; affected pages rendered and remaining pagination
reviewed. Source archive compiled independently (three passes to settle labels),
with identical extracted text and no remaining LaTeX warnings. No simulations.

## Presentation figure collection — rendered from saved results

Codex for Xiaodi: added a shared scientific Matplotlib style and a render-only
refresh entry at `src/scripts/refresh_presentation_figures.py`. Updated the
ordinary plotting functions and separated sphere plotting from numerical-result
saving. Fifteen figure pairs (300 dpi PNG plus vector PDF) are available in
`src/outputs/presentation/`, grouped by experiment with a source-hash manifest.
Original NPZ/CSV files and experiment parameters were preserved. The active
sphere CSV now contains seven even grids N=68,78,86,94,102,112,120; these were
already saved before this plotting task. No new FDTD experiment was run.

Checks: syntax; refresh with solver forbidden; plotted sphere values equal the
saved data after percentage conversion; style restoration; tiny synthetic
PNG/PDF/GIF renderer smoke check; source hashes; all fifteen PDF page/text checks;
visual review of all PNGs, convergence grayscale and a rendered convergence PDF.
The fitted convergence orders are measured from existing data, not new results.
Current-source FFT is recomputed separately and is not the dipole benchmark.
Old volume animations and final PML slices were not regenerated because their
raw arrays are not archived; the updated style applies on the next normal run.
The HTML viewer is unchanged. No commit or publication.

## Even-grid entry preview repaired

Live reinspection found the entry preview still using the old ceil formula,
while the backend used even counts. The entry now calls the same helper;
regression checks explicitly cover printed counts and duplicate rejection.
Three non-simulation checks passed. No experiment outputs were regenerated.

## Even sphere-convergence grids — code checked

Each requested count now rounds upward: N=2*ceil(N0*refinement/2).
Entry previews and actual solves share even_grid_count. For N0=62 the counts
are62,70,78,86,94,102,110. Three non-simulation tests passed, including
solver-boundary interception. No experiments or outputs were regenerated;
the user runs them. Saved tolerance6 degrees and prior outputs are preserved.

## Separate sphere convergence entry — code checked, experiments user-run

Owner: Xiaodi; actor: Codex; main0fcf6f1. User requested a short standalone
sphere-convergence file and explicitly deferred experiments to themselves.
Created src/fdtd/sphere_convergence.py (76 lines): editable settings, shared
configure_grid, seven-grid loop, errors/orders and output saving. It reuses
sphere_error_analysis.py for numerical kernels; no old two-box logic is copied.
err_analysis.py again contains only its original PML/reference workflow;
all original function bodies and names match the pre-sphere-change backup.
Math and execution instructions updated in src/README.md.

The preceding seven-grid experiment was interrupted with Ctrl-C (exit130)
on this request; existing completed outputs were retained. The seven-case
sweep is NOT claimed complete. No additional solver runs were launched.
Validation consisted only of AST syntax checks and three non-simulation tests:
mocked seven-grid routing, exact-power-law observed order and analytic sphere
norms, with yee_solver.solve forbidden by a raising sentinel. All passed.
The source/PML comparison policy and previously documented failing legacy
assertions are unchanged. Run sphere_convergence.py when ready for experiments.

## Sphere-field verification with phase-selected grids — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex; main0fcf6f1. err_analysis.py now defaults to
ANALYSIS_MODE="sphere", dispatching to src/fdtd/sphere_error_analysis.py.
Original PML functions are preserved verbatim (old main renamed main_pml);
mode="pml" selects that historical test. The homogeneous dipole benchmark
uses the actual Yee solver, normalized dipole deposition, native component
interpolation and aligned H. Exact fields enter only error evaluation.
It measures full E/H and n-cross-E/H on R=.325 with area-weighted norms.
No exterior reconstruction or dielectric-sphere validation is claimed.

Shared fdtd_3d.configure_grid accepts explicit benchmark settings and
apply=False; it chooses from p_dot's spectrum and L=RADIUS without modifying
ordinary example globals. The ordinary no-argument behavior is retained.
Preserved saved freq.PHASE_TOL_DEG=3 (intervening authorship unknown).
At energy retention99.99%, cutoff3.46875, c1, h_limit=.023112323, the selected
N is87, actual h=.022988506. Default refinement factors(1,1.25,1.5) give
N87/109/131. Set(1,) for one solve. Full mathematical derivation and error
normalizations are in src/README.md, Sphere-field verification.

Actual three-grid runs completed with T_END2, CFL.95, epsilon=mu=1,
24x48 sphere points, point moment(1,-1,1), duration1, box[-1,1]^3 and PML.4.
Relative space-time L2 errors in percent [E,H,Et,Ht]:
N87 [.848122,.990424,.848483,.978765];
N109 [.539094,.644130,.539455,.636785];
N131 [.384180,.428583,.392810,.422101]. All decrease; observed adjacent
orders range1.73-2.24, not a proven universal order. PNG error/convergence
plots were rendered and inspected; NPZ/CSV stored under
src/outputs/sphere_verification/. No spatial histories beyond scalar norms
are stored. PML effects remain included; this test does not isolate them.

Validation:24 focused tests passed (sphere5, auto-grid5, spectrum9, existing
FDTD dipole5), including real solver refinement and moment conservation.
The old nonuniform PML suite still has two failing subcases: its assertion
expects a50-step margin while the saved implementation uses20. Reproduced
both failures with the pre-task backup, and preserved that unrelated policy.
No claim that the entire repository test suite passes. Hash/AST checks
confirmed unrelated Python code and ordinary source/material functions
unchanged. Remote fetch failed DNS; no publication or memory edits.

## Active sphere material — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex; main at 0fcf6f1. User reported that changing
SPHERE_EPSILON to 2 left automatic sizing at 108 cells. Disk inspection found
SPHERE_EPSILON=2 but epsilon(default=True) returned uniform DEFAULT_EPSILON=1.
Changed epsilon's default to False and documented the branch selection, so
both sizing and solve use the intended sphere. Kept all material values and
geometry unchanged. Verified center epsilon2, exterior epsilon1, explicit
uniform override1 and identical material callable in solver settings.
Actual setup now gives speeds(.70710678,1), cutoff4.75, h_limit=.010043889,
actual h=.01, cells(200,200,200), PML40 and thickness.4. Fourteen focused
tests passed; no full 200-cubed simulation was run. Earlier results below
used the uniform material and remain historical.

## Automatic grid selection in fdtd_3d — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex; main at 0fcf6f1. AUTO_GRID=True now calls
configure_grid() before the main FDTD run. The existing saved 50-cell counts
are initial material-sampling/minimum counts; their change from the earlier
100-cell record has unknown authorship. Accuracy and FFT controls remain in
freq.py. The algorithm computes the full-pulse energy cutoff, samples native
Yee materials, estimates h, rounds N upward and checks the new grid's material
extrema until the count settles. It updates NX/NY/NZ and PML_CELLS in memory.
Set AUTO_GRID=False for manual counts. Currently automatic sizing requires a
cubic box. get_simulation_settings remains a pure reader for analysis scripts.

Actual saved settings select (108,108,108), cutoff4.75, speed bounds(1,1),
h_limit=.018620316 and actual h=.018518519. PML thickness .4 becomes 22 cells
(actual .40740741); the inner interface shifts with rounding. Outer bounds,
material/source functions and solver remain unchanged. FFT arrays match the
pre-task outputs exactly. Fourteen focused tests passed, including a small
actual Yee/PML solve, script-entry source isolation, solver handoff, manual
mode, material contrast and exact dispersion checks. No full 108-cubed run
or animation export was performed. Source/interface and PML errors still
need separate checks; sampled bounds can miss subgrid features. Fetch failed
DNS; no commit/push. Earlier sections describe historical behavior.

## Material-based grid-spacing estimate — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex; main at 0fcf6f1. freq.py now derives speed
bounds from epsilon on native E edges and mu on native H faces, using the
current full computational grid and the solver's sample_material function.
Removed manual WAVE_SPEED. Separate extrema give conservative sampled bounds:
c_min=1/sqrt(epsilon_max*mu_max), c_max=1/sqrt(epsilon_min*mu_min).
The slow bound determines lambda_min; the fast bound determines the nominal
CFL timestep. The phase factor is now 1-(c_min/c_max)^2*cfl^2/3.
This is a local homogeneous-dispersion estimate, not a global heterogeneous
error guarantee. Material features between grid samples may be missed.

Nine focused tests passed, including exact axis-dispersion comparisons,
constant/piecewise media, separated extrema and native Yee sampling shapes.
Actual saved medium gives c_min=c_max=1 and h=.018620316 with cutoff4.75,
phase tolerance5 degrees and distance.325. A separate in-memory epsilon4
sphere in epsilon1 background, mu1, gives bounds(.5,1) and h=.005724142833.
FFT arrays and spectrum PNG are unchanged. Source, solver, PML, plotting
code and all unrelated Python hashes are unchanged. Sentinels verified no
FDTD solve or spatial-current sampling. No automatic grid edit or publication.
Earlier entries below retain their historical settings and results.

## Phase-based grid-spacing estimate — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex; main at 0fcf6f1. freq.py now prints h from the
computed energy cutoff and a leading-order cubic Yee phase-dispersion formula.
Editable PHASE_TOL_DEG=5, PROPAGATION_DISTANCE=.325 and WAVE_SPEED=1 are at the
top; CFL is read from fdtd_3d.py (.95). Axis propagation supplies the largest
leading-order directional factor. This is a homogeneous-medium estimate,
not an exact error bound or automatic solver-grid modification. PML remains
unchanged at the user's request.

Intervening saved FFT settings DT=.0001 and ENERGY_FRACTION=.9999 are retained
(authorship unknown). Actual run: f_max=4.75, retained99.9903%, lambda_min=
.210526, h_estimate=.018620316. Six focused tests passed, including comparison
with the exact axis dispersion at a small phase tolerance and scaling checks.
FFT arrays and cutoff match pre-edit values; source, solver and unrelated
Python file hashes are unchanged. Plot labels now display 99.99% accurately,
and the regenerated PNG was visually inspected. No FDTD solve or Git publish.
Earlier entries below retain their historical parameters/results.

## 99% waveform spectral-energy cutoff — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex; main at 0fcf6f1. freq.py now computes the
cumulative trapezoidal integral of abs(g_hat)**2 over the full computed
positive-frequency band. ENERGY_FRACTION=.99 selects the first frequency
node with at least 99% retention; a zero waveform has no relative cutoff.
The existing four-array FFT return contract remains unchanged. The plot
includes cumulative energy, the target and a cutoff marker; F_MAX remains
only a display limit. Source and Yee solver are unchanged.

Current saved DT=.1 (an intervening change from the earlier .00001 record),
END_TIME=None -> 2, ZERO_PADDING=16. Measured cutoff 2.53125 cycles/time unit,
99.1505678% retention over [0,5]. At DT=.05/.025/.001 the same selected
frequency node retains 99.0770198%/99.0725271%/99.0722299% respectively.
Four focused tests passed, including exact integrals on nonuniform grids,
scale/phase invariance, target crossing and zero/invalid input. Parseval
checks and comparison of all original FFT outputs passed; the three-panel
PNG was regenerated and visually inspected. No FDTD solve or filtering.
The metric concerns the sampled waveform, not an electromagnetic error bound.

## Direct temporal-waveform FFT — verified locally, 2026-11-28

Owner: Xiaodi; actor: Codex side conversation; main at 0fcf6f1. User requested
transforming g(t) directly. src/fdtd/freq.py now calls current_waveform(t),
without custom_current or a spatial point. current_spectrum(dt, end_time)
returns four one-dimensional arrays: times, waveform, frequency and complex
spectrum. save_current_spectrum in plot_fields.py now exports two dark panels
for g(t) and abs(g_hat). src/README.md documents the changed contract.
The saved DT=.00001, END_TIME=None, F_MAX=30 and ZERO_PADDING=16 are preserved.

Known DC/cosine/sine coefficients, direct complex-exponential summation,
zero signal and invalid sampling checks passed. The actual main run used
200000 samples over [0,2), yielding 1600001 spectral values and regenerated
src/outputs/current_spectrum.png; visually checked. With the saved parameters,
g(t)=(1-cos(4*pi*t))/4 on (0,1); coefficients at f=0 and f=2 match .25 and
-.125 within 1e-12. Raising sentinels verified no custom_current sampling or
Yee solve ran. Source hashes and comparison outside save_current_spectrum
confirm unrelated Python files/functions unchanged. No Git mutation or push;
read-only remote PR review found none. Prior source/component spectrum notes
below describe the superseded interface. F_MAX is a display limit, not a
frequency cutoff, and direct g(t) interpretation assumes separability.

## Current-spectrum cleanup — verified locally, 2026-11-27

Owner: Xiaodi; actor: Codex; main at 0fcf6f1. The existing temporal source
factor is now current_waveform(t) in src/fdtd/fdtd_3d.py. custom_current
calls it, preserving the implemented cosine waveform; stale sine comments
were corrected. src/fdtd/freq.py has a shorter array/FFT contract, an explicit
ZERO_PADDING setting and the justification J_hat(x,f)=F(x)*g_hat(f).
The existing current_spectrum API and component plots are retained.

Verified exact agreement with the saved pre-edit current/FFT arrays at three
probes and two sampling settings; verified separability and the Fourier sign
and dt scaling against an explicit exponential sum. Invalid sampling checks
passed. Plot rendered and visually inspected using the sci environment;
no FDTD solve ran. All other Python source hashes are unchanged. Remote
fetch failed DNS; connector reports no open PRs. These edits are local only.

## Reference-style LaTeX formatting — verified locally, 2026-11-27

Owner: Xiaodi; actor: Codex; local main at 0fcf6f1. User requested that the
complete existing electromagnetic report match physical_informed_iter_solver.pdf.
Only typography, pagination and source packaging are in scope. The original
26 November scientific content, data and figures remain the report snapshot.
Updated PROJECT_PROGRESS_DRAFT.tex/.pdf and the portable
PROJECT_PROGRESS_LATEX.zip, with build instructions in
PROJECT_PROGRESS_LATEX_README.md. The 15-page report uses Letter paper,
12-point Palatino body/math, Helvetica headings, thin rules and plain page
numbers. Its preamble was reconstructed from the reference PDF; the original
reference .tex was not available.

Verification: two-pass pdfLaTeX compilation and visual inspection of all
15 pages; changed pages re-inspected after pagination fixes. No overfull
boxes, missing glyphs or undefined references. Normalized body wording is
unchanged, as are all 27 displayed equations, six table bodies, three figure
assets and 29 protected files. The five-member source ZIP compiles in an
independent directory and produces identical per-page extracted text.
Missing Palatino/Pazo and Helvetica font packages were installed into the
existing TinyTeX installation. No numerical code or simulation was changed;
later spherical-harmonic results were not added to this dated report snapshot.

## Spherical-harmonic dipole benchmark — verified locally, 2026-11-26

Owner: Xiaodi; actor: Codex; main, base 0fcf6f1. New independent entry point
src/fdtd/spherical_dipole_check.py uses exact dipole sphere E/H, real spherical
harmonic projection and outgoing Maxwell radial propagation. The radial
transfer is a causal rational ODE plus a delay, with all near-field terms.
It uses no FFT or direct Green-function surface sum. project_surface accepts
the existing sphere-history format; reconstruct_fields receives only modes
and does not consult the source or analytic observer field.

Default measured run: R=.325, centered P0=(1,-1,1), duration1, epsilon=mu=1,
POINT=(.45,.10,.05), L_MAX=1, 32x64 angular samples, dt=.005 and sphere times
[0,2.5]. Observation times are [.13868092477478522,2.638680924774785]. Relative
time-L2 E/H errors are .0007229818798963905/.0007497355067637515 (ratios),
or .072298%/.074974%. Peak-normalized maxima are .0007284292974638683 and
.0007116211740123115. Calculation took .236 s excluding plots in this run;
no comparable direct-integral timing or speedup is claimed. Two dark PNGs
and spherical_dipole_validation.npz are in src/outputs/spherical_dipole/.

Six new tests passed (2.463 s), covering angular orthogonality, both TE/TM
polarizations, nonunit material constants, polar observer directions, time
and angular refinement, displaced-source truncation and input/time coverage.
The extended zero-reference test also passed (.038 s). Eight existing
analytic-integral tests passed (1.933 s). With source offset (.08,-.04,.02),
32x64 samples and dt=.0025, increasing L_MAX=1,2,4,6 reduces E/H errors from
.404825/.453203 to .000941173/.000950761. This exercises higher modes, unlike
the centered dipole. Saved default metrics were independently recomputed.

Plotting remains in plot_fields.py with an optional method_label; its default
Integral legend is preserved. All other pre-existing source/test files match
the pre-task hashes. Assumptions include zero initial fields, zero net charge,
a homogeneous source-free exterior and outgoing data. Centered numerical
differentiation can smear a sampled wavefront by one timestep. High-order
conditioning and actual FDTD-fed modal validation remain untested. No solver
edits, FDTD run, staging, commit or publication were performed for this task.

## LaTeX progress report — 2026-11-26

Converted the approved English draft to docs/PROJECT_PROGRESS_DRAFT.tex and
rebuilt docs/PROJECT_PROGRESS_DRAFT.pdf with pdfLaTeX. The 13-page report now
has native, editable mathematics: all 27 displayed equations are retained
verbatim, together with the same six tables, three figures and numerical
results. Future report edits should use the .tex source; the earlier .md
and ReportLab builder remain unchanged as the previous-format snapshot.

docs/PROJECT_PROGRESS_LATEX.zip contains the .tex source, all required figure
assets and docs/PROJECT_PROGRESS_LATEX_README.md (at the archive root).
It can be uploaded directly to Overleaf or compiled locally with pdfLaTeX.
The extracted ZIP compiled independently twice, and its 13-page text matches
the reviewed PDF. All pages were visually checked; there are no overfull
boxes, missing references or compile errors. Key numerical values and source
hashes were checked. No solver changes, simulations, commits or publication.

## English project-progress draft — 2026-11-26

Prepared docs/PROJECT_PROGRESS_DRAFT.pdf (13 pages) and its editable English
source, docs/PROJECT_PROGRESS_DRAFT.md. The draft covers the original goal,
Maxwell/Yee equations, PEC/PML and reference comparisons, variable materials,
optional bunny geometry, sphere extraction, retarded surface reconstruction,
analytic verification, measured results, limitations and next experiments.
Three figures are retained in docs/project_progress_figures/; the compact
evidence manifest is docs/PROJECT_PROGRESS_DRAFT_DATA.json. The reproducible
document builder is src/scripts/build_project_progress_pdf.py.

Latest saved full-workflow evidence now uses 120^3 cells in [-1,1]^3,
256x256 sphere points, h=1/60 and dt=2.5/372. Recomputed reconstructed E/H
relative time-L2 errors are .5168189858% / .5194543631%. The report separates
this saved run from the earlier fixed-16x32 grid-refinement experiment and
the fixed-spacing 80^3/A=1 versus 120^3/A=1.5 boundary check below.
The older entries remain historical records, not current parameter defaults.

Every PDF page was rendered and visually checked; reported metrics were
independently recomputed from saved arrays. No solver/test changes, new
production simulations or test-suite rerun were made for this document.
The source/test hashes match the pre-task snapshot. No commit or publication.

## FDTD-to-surface analytic validation — 2026-11-26

Owner: Xiaodi; actor: Codex; main, base 0fcf6f1; implemented and verified locally.
New src/fdtd/fdtd_dipole_check.py runs the existing Yee solver with a discrete
point-dipole current, extracts native-interpolated/time-aligned sphere E/H,
and calls the existing retarded integrator. Exact fields are references
only; no analytic fields overwrite numerical solution/surface samples.
All benchmark parameters, including GRID_N=80, are at the file top.
Source deposition preserves each component's integrated moment and centroid;
the timestep-averaged current telescopes to zero final polarization. Finite
source support shrinks with h; its discretization error is included.

Actual default run: [-1,1]^3, 80^3 cells, h=.025, CFL=.7,
dt=.0100806451613, 248 updates to T=2.5, epsilon=mu=1,
P0=(1,-1,1), pulse duration1, R=.325, 32x64 sphere points,
POINT=(.45,.10,.05), PML length .4, order3, target1e-10.
Relative time-L2 E/H errors against the analytic dipole:
- Sphere (area-weighted L2): .8708968882% / .8085024875%.
- Direct FDTD point probe: 1.3271134223% / 1.3876435311%.
- Reconstructed point fields: 1.1500812029% / 1.1523425558%.
Solve plus callbacks took 14.040 s. Three PNGs and NPZ under
src/outputs/fdtd_dipole/ were inspected; formulas and metadata match.

Verified 13 analytic/FDTD-dipole tests (13.330 s), 10 existing reconstruction
tests (6.086 s), plus the tightened source-stencil-clearance test (.154 s).
At fixed 16x32 sphere sampling, grids 24,40,64 give decreasing surface,
probe and reconstructed errors, approximately second order. Default-grid
boundary check expanded to [-1.5,1.5]^3 / 120^3 cells, keeping h, dt, all
248 steps, source, sphere, observer and PML thickness fixed. E/H relative
time-L2 field changes were 5.56482e-6 / 5.33307e-6 at the direct probe and
5.31793e-8 / 5.73547e-8 after reconstruction (ratios, not percentages).
The expanded solve plus callbacks took 53.827 s. Measured refinement and
boundary summaries are saved as grid_refinement.json/boundary_check.json.
Boundary sensitivity is much smaller than total error in this experiment;
this is evidence for the homogeneous dipole benchmark, not a universal
solver guarantee or a claim of zero PML error.

Original analytic-only checker remains; its exact functions now accept
optional explicit parameters, retaining existing defaults and the user's
128x128 sampling. Plotting stays in plot_fields.py (new stage-error plot,
optional direct-probe overlay). Normal fdtd_3d/custom_current, Yee solver,
field extraction, err_analysis and near-to-far files are unchanged from
this task's snapshot. No staging, commit, publication or memory update.

## Standalone analytic dipole check — 2026-11-26

Owner: Xiaodi; actor: Codex; main, base 0fcf6f1; implemented and verified locally.
New src/fdtd/analytic_dipole_check.py prescribes p(t)=P0*sin(pi*t/Tp)^4
on 0<t<Tp, zero otherwise, and supplies exact homogeneous-medium sphere
fields to the existing retarded integrator. Exact observer fields are an
independent reference. This ideal point dipole is a separate source from
custom_current; no FDTD solve or PML is used by the benchmark. Editable
moment, material, sphere, observer and sampling constants are at its top.
Plotting remains in plot_fields.py; the existing error plot now accepts an
optional reference label (default FDTD), and a new plot shows all six signed
field components against the exact values.

Ran the configured analytic main: R=.325, point=(.45,.10,.05), epsilon=mu=1,
P0=(1,-1,1), Tp=1, 32x64 sphere points, dt=.005, t=0..2.5 (501 records).
Relative time-L2 E/H errors: .1276119268% / .1410636969%.
Maximum peak-normalized E/H errors: .1123488198% / .1223425508%.
Both PNGs and the parameterized NPZ are saved under
src/outputs/analytic_dipole/ and were visually/data inspected.

Eight new tests passed in 2.196 s; ten existing reconstruction tests passed
in 4.747 s. Checks include moment derivatives, exact-field causality,
nonunit-medium Maxwell curl residuals (about 1.4e-8), no FDTD/source calls,
quadrature area, zero-reference metrics, invalid configurations, and
angular/time convergence. At fixed dt=.0025, E/H relative time-L2 errors
fell from (.0156927,.0184097) for 8x16 points to (.000921104,.00105339)
for 32x64 points. At fixed 32x64 points, dt .04 -> .01 reduced errors from
(.0415203,.0406081) to (.00316065,.00324090).

This validates quadrature, time differentiation and delay interpolation,
not the FDTD/custom-current/PML accuracy. Source/solver/extraction/analysis
files and existing tests match the pre-task snapshot; user's GRID_N=160
and 256x256 near-to-far settings remain. No commit or publication.

## Editable near-to-far grid — 2026-11-26

Owner: Xiaodi; actor: Codex; main, base 0fcf6f1; implemented and verified locally.
src/fdtd/near-to-far-field.py now exposes GRID_N=120 at line 27.
main uses (GRID_N,GRID_N,GRID_N) in the inherited computational box and
recalculates PML cells from fdtd_3d.PML_length. GRID_N=None inherits NX,NY,NZ.
Bounds, current, materials, duration and CFL still come from fdtd_3d.py.
The user-editable 256x256 angular sampling and fdtd_3d's current 100^3,
T_END=2, target-reflection=1e-12 settings were preserved.

Verified main passes 120^3/24 PML cells, None passes 100^3/20 PML cells,
invalid grid counts fail before solving, and a complete temporary 40^3 run
produces matching grid/physical-bound metadata and finite validation metrics.
Only main and the top-level setting changed in source; existing helpers and
all other source/test files are unchanged. Production outputs were not
regenerated. README updated; no commit or publication.

## Retarded reconstruction point validation — 2026-11-26

Owner: Xiaodi; actor: Codex; main, base 0fcf6f1; implemented and verified locally.
Approved validation point: (0.45,0.10,0.05). One FDTD run now records both the
sphere and direct native-interpolated E/H probe. validate_reconstruction
compares them at identical solver times, without a waveform shift. Error
formulas are documented beside the calculation. The new plot function in
plot_fields.py saves peak-normalized vector errors and absolute-error/FDTD
norms on log axes. Zero-reference relative metrics are NaN; saved data are
not clipped. The default log display shows eight decades below the maximum.

Ten relevant tests passed in 4.913 s: analytic spatial/time convergence,
material/causality checks, exact agreement with an independent probe-only
solve, one-solve recording, norm definitions and invalid point handling.
Ran the actual saved configuration: 80^3 cells, CFL=.95, T_END=1.5,
dt=.0136363636364, 110 updates, 111 records, R=.325 and 64x128 sphere points.
The existing cosine custom_current and homogeneous epsilon=mu=1 were used.
Relative time-L2 E/H errors were 1.225803% / .598658%; maximum peak-normalized
errors were 1.551054% / .959176%. These are consistency errors against
numerical FDTD, not exact-field accuracy. At the final time the instantaneous
H ratio is 16.9573%, so the aggregate metrics are not per-time guarantees.

Saved reconstruction_validation.npz and reconstruction_error.png in
src/outputs/near_to_far_field/; inspected the plot and verified saved times,
shapes, direct probe arrays and error formulas. The ordinary sphere/exterior
outputs were refreshed by the same entry point. FDTD plus callbacks took
6.889 s; far-observer and validation integration took .756 s and .763 s.
Existing kernels, old plotting functions, solver, source/settings and
unrelated edits are preserved. Files: src/fdtd/near-to-far-field.py,
src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py, src/README.md
and project records. No commit or GitHub publication in this task.

## Sphere sampling without redundant poles — 2026-11-26

Owner: Xiaodi; actor: Codex; local work on main, base 0fcf6f1.
The user requested removal of the two zero-weight pole samples while
reviewing the radius, area weights, interpolation and retarded-time logic.
Implemented in the shared sampler, preview, quadrature and affected tests.
New histories have Ns=N_THETA*N_PHI; polar-cap areas remain in the existing
latitude weights. Per-point delays, interpolation and Maxwell kernels are
unchanged. Old saved histories with zero-weight poles remain compatible.
All eight near-to-far tests passed. At equal angular resolution, the analytic
reconstruction before/after removal is bit-for-bit identical. The existing
direct-FDTD benchmark now explicitly uses its validated CFL=.7, independent
of the editable production CFL=.9; its old failure at .9 was reproduced
before applying that test-only correction. A temporary geometry preview was
rendered and checked. No production FDTD run or old-output replacement.
Concurrent grid/angular parameter edits were preserved and recorded in
TIMELINE.md. Existing unrelated edits and saved simulation histories remain
untouched. These changes are local; no commit or publication was requested.

## Near-to-far-field publication — 2026-11-25

Publication confirmed: commit 0fcf6f1 is on GitHub main.
The connector independently verified the head and the six-file change list.
Other local changes remain uncommitted; the confirmation note is local.

Owner: Xiaodi; actor: Codex. This change set adds the direct retarded
latitude/longitude surface integrator, its exterior plotting function,
eight numerical tests and run instructions. It records E/H histories from
the existing Yee solver and reconstructs an exterior point without FFT
or an unknown-current solve. Source/settings remain in fdtd_3d.py.

Publication scope: src/fdtd/near-to-far-field.py, the save_exterior_fields
addition in src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py,
the relevant src/README.md section, and project status/timeline records.
Other local spectrum, analysis, viewer and parameter edits are excluded.
Generated PNG/NPZ outputs stay local. The current script observer is
(2,5,10); the recorded November 24 production validation used (2,0,0).
The published fdtd_3d settings stay at the existing repository values;
the local 50^3/CFL=.9 edits are preserved without publication.

The integrator requires a homogeneous exterior and sufficient time history.
The November 24 analytic convergence and 150^3 validation are recorded in
TIMELINE.md. All eight numerical tests passed again on the isolated, exact
publication tree on November 25. Geometry/material preflight also passed
with the existing repository defaults. This is not a new full-size run.

## Direct time-domain exterior fields — implemented, 2026-11-24

Owner: Xiaodi; actor: Codex; branch main, base 364f842. Added
src/fdtd/near-to-far-field.py: records native-interpolated, time-aligned E/H
on the existing source-centered sphere; assigns latitude-patch areas; forms
equivalent currents/charges; interpolates delayed data and time derivatives;
and directly sums the full finite-distance Maxwell kernels. No FFT, modal
expansion, unknown-current solve or feedback to FDTD. Exterior material
constants are checked on native grids with a homogeneous interpolation
collar; future unrecorded data are rejected. Codex did not edit the source
settings, solver or extraction. Plots remain in plot_fields.py.

Eight tests passed, covering analytic causal-dipole angular/time refinement,
nonunit backgrounds, area weights, causality, material containment and an
actual direct-FDTD probe comparison. At fixed dt=.005, the largest relative
E/H error among two analytic point/time cases decreased from .0182369 to
.00443707 to .00112565 for 8x16, 16x32 and 32x64 quadrature. The actual
FDTD probe's relative time-L2 E/H errors decreased from (.03357,.04531) to
(.01080,.00986) when refining 24^3 to 48^3. These are specific validation
cases, not error bounds for all configurations.

Ran the saved 150^3, T_END=1.5 configuration: 279 updates, dt=1.5/279,
sphere R=.325, 514 samples, and 280 E/H snapshots. Reconstructed (2,0,0)
over observer times [1.675,3.175]. Saved surface_history.npz,
exterior_fields.npz, near_to_far_field.png and sphere_samples.png under
src/outputs/near_to_far_field/. Both PNGs visually checked; reloading the
history reproduces stored exterior arrays exactly. Observed solve+record
time 147.580 s; integral .062 s (one run, not a general benchmark).
README documents configuration, formulas and reuse. No commit or push.

Final observation at 17:32:45-05:00: external saved edits changed NX/NY/NZ
from 150 to 180 and err_analysis safety from 15*dt to 20*dt during this task.
Authorship is unknown; both changes are preserved. The generated artifacts
and reported production run are explicitly the completed 150^3 case.
The next script run reads the saved 180^3 setting; that case was not run here.

Limits: homogeneous lossless exterior and accurate outgoing surface data
are required. Sampling cannot detect unresolved material features; nearby
observers need angular refinement. A longer requested waveform needs a
longer FDTD recording. This baseline is ready for further sphere/time
resolution comparisons; no new-method or production accuracy claim.

## Current spectrum — 2026-11-24

Owner: Xiaodi; actor: Codex; branch main, base 364f842. Added
src/fdtd/freq.py and save_current_spectrum in plot_fields.py. Samples the
saved custom_current at CUSTOM_CENTER without a solver run; returns signed
Jx/Jy/Jz and complex dt-scaled rFFTs. Editable DT is independent of CFL;
END_TIME=None uses fdtd_3d.T_END, and F_MAX controls only the displayed range.
The black-background src/outputs/current_spectrum.png shows all three time
traces and spectra in cycles per solver time unit. Eightfold zero padding
refines the frequency grid, not the record's resolution.

Known sine/cosine/DC coefficients, direct DFT, Parseval, zero current and
invalid sampling checks passed. For the configured pulse, dt=.001 and
T=1.5 gave 1500 samples; the displayed FFT-grid peak is near f=1.08333.
Compared with its analytic finite-pulse transform over 0<=f<=10, maximum
absolute error was 5.98e-13 or smaller. PNG generated and visually checked.
Existing solver/source/analysis/extraction files are unchanged. No commit
or push; src/README.md documents the new entry point.

## English theory guide — 2026-11-22

Owner: Xiaodi; actor: Codex; branch main, base 364f842. Completed local
docs/THEORY_GUIDE.md and its nine-page PDF, docs/THEORY_GUIDE.pdf. Covers
continuous Maxwell/equivalence equations, exact retarded field kernels,
native Yee extraction, sphere quadrature, time histories, running DFT/FFT
costs, validation and the Schneider reading map. Distinguishes current
snapshot extraction from planned exterior reconstruction.
Checked local links, area weights, arithmetic and unchanged Python hashes;
verified the explicit kernels using analytic causal-dipole traces at two
exterior points. Rendered and inspected all PDF pages. No FDTD rerun or
reconstruction implementation. Both guide files are local under the current
Git ignore allowlist; publication rules were not changed. No commit/push.
Next proposed implementation, pending a user request: weighted surface
histories and a small analytic exterior-reconstruction test.

## Nonuniform-material error analysis — 2026-11-22

err_analysis.py now permits nonuniform positive stationary isotropic epsilon
and mu inside the physical box. It validates a homogeneous exterior on both
grids, uses the maximum of native-material speed bounds for shared CFL/time
planning, and checks matching material samples in the overlap. Optional
WAVE_SPEED_BOUND supplies a known global upper bound for unresolved extrema.
The existing 50*dt reserve and native-grid error formulas remain unchanged.
Uniform regression, slow/fast heterogeneous sphere pairs, six unit tests,
and small main-to-PNG/CSV integration passed. No full configured run or
claim of zero discrete boundary contamination. Supersedes older uniform-only
analysis notes below.

## Interactive |E| box viewer — 2026-11-21

Added a standalone fdtd_3d_magnitude.py entry point and Plotly volume export
in plot_fields.py. Reads shared settings, retains current material, only
exports offline interactive HTML. Actual80^3/297step run and browser rotation,
time-selection/rendering checks passed. Display samples max32points/axis;
solver unchanged. No bunny and no ordinary PNG/GIF export in this entry point.

## Bunny field overlays — 2026-11-20

E/H exports now show a translucent bunny in 3D and gold mesh cross-section
outlines on slices through its bounding-box center. Bunny views focus on the
physical domain. These are continuous mesh overlays; Yee material remains
staircase sampled. Verified a 40^3, 40-step run and E/H PNG/GIF exports in a
temporary directory; rerun the bunny entry point to refresh full-size outputs.

## Optional dielectric bunny — 2026-11-20

fdtd_3d_complex_geometric.py reuses shared grid/PML/source settings and the
unchanged solver, replacing the medium with a closed bunny (epsilon=4) in
background epsilon=mu=1. Native E-grid inside/outside masks; no smoothing.
One-cell clearance and external-source placement checks are enforced.
plot_fields.py exports a mesh/source preview; E/H outputs use a separate bunny
folder. Dependencies trimesh 5.2.1 and rtree 1.4.1 installed in sci.
Verified box classification, 40^3 eight-step E/H run and four image exports,
PML placement rejection, and four existing material tests. Not a convergence
study; full configured 90^3 simulation has not been run.

## Both E and H visualization — 2026-11-20

The ordinary fdtd_3d.py run now solves once and exports separate E/H PNGs
and GIFs through plot_fields.py, using the same time-aligned snapshots.
Output names are fdtd_3d_E.png/.gif and fdtd_3d_H.png/.gif in src/outputs.
A 12^3 two-step test produced four readable artifacts, including two
three-frame GIFs. Current large-run parameters and old outputs were preserved.

## Spatial material functions and custom source only — 2026-11-20

fdtd_3d.py now defines epsilon(x,y,z) and mu(x,y,z), both returning 1 by
default, and retains only custom_current as a source model. The solver samples
epsilon on E edges and mu on H faces once, uses local materials in PEC/PML
updates and H output alignment, and bounds CFL using separate material minima.
PML layers/interfaces must be homogeneous. Returned epsilon/mu retain the input
scalars/callables; epsilon_fields/mu_fields hold the sampled arrays.
The existing reflection-time analysis reads these functions but explicitly
rejects nonuniform media because its timing model is homogeneous-only.
Four material tests passed, including local update, Gauss laws, scalar/callable
equivalence and validation. Small ordinary export and analysis runs passed.
No bunny, integral representation, or full configured run was added.

## Sphere field extraction — 2026-11-20

For Xiaodi, field_extraction.py now generates a source-centered sphere strictly
inside the physical domain and samples each native Yee component using trilinear
interpolation. Default 16x32 rings plus two poles give 514 unique samples.
extract_sphere(result) returns one time-aligned E/H snapshot and geometry;
running the file only saves a geometry preview via plot_fields.py.
Analytic multilinear interpolation and a small PML-solver integration check passed.
Time histories and surface quadrature are not yet implemented.

## Error/reference norm plot — 2026-11-19

Added a separate dark-background logarithmic figure, pml_error_norms.png,
with E/H panels showing absolute discrete L2 differences and reference norms.
err_analysis.main saves it automatically alongside the existing error plot/CSV.
Rendered and visually checked using the existing 356-sample CSV; no solver rerun.
Current saved analysis uses safety=50*dt; the older three-step entry below is historical.

## PML norm CSV columns — 2026-11-19

Analysis now appends pml_L2_E and pml_L2_H, the PML field norms over the
shared physical region, alongside the reference norms. Peak-normalized errors
are unchanged. Small-run CSV checks passed; existing full-run CSV is preserved
and receives the new columns on the next analysis run.

## Safety reserve — 2026-11-19

At Xiaodi's request, analysis now requires T_end + 3*dt < t_return.
The total three-step margin includes the forward H half-step. Timing-only
checks passed; existing plots have not been regenerated for this change.

## Timing and progress — 2026-11-18

For Xiaodi, run_metrics.py provides editable timing, progress and core FLOP
estimation functions. Both entry points now report each solve; GIF export has
separate frame progress/timing and analysis reports the paired total. Counts
are formula-based core arithmetic estimates, not hardware measurements.
Small PEC/PML runs retained bitwise-identical E/H with instrumentation;
hand-count FLOP checks and a real two-frame PNG/GIF export passed.
Full current-grid timing was not run; no performance speedup is claimed.

## Peak-normalized errors — 2026-11-18

At Xiaodi's request, E/H differences are now divided by the maximum respective
reference norm over the sampled observation interval. Equations are beside
the calculation in err_analysis.py. CSV retains absolute and reference norms;
plot_fields.py labels the curve Peak-normalized L2 error. An entirely zero
reference gives NaN. Small nonzero/zero-source checks passed. Replotted the
previously measured 80^3/160^3 diagnostic data (no full rerun): peak normalized
E/H errors are 6.04379e-6 / 6.52354e-6. Earlier instantaneous-relative plots
and their metrics are superseded by this definition.

## Relative error over time — 2026-11-18

For Xiaodi, err_analysis.py now runs both domains from t=0 and computes
relative discrete L2 errors for E/H at every step in the observation interval.
Native Yee components are cropped to the shared physical domain without
averaging. Temporary PML samples are deleted as reference samples are compared.
Zero reference norms give NaN (undefined), not an invented denominator.
main saves pml_error_history.png and .csv in src/outputs; plotting remains in
plot_fields.py. It no longer calls the final-field comparison plot.
The configured 50^3/76^3 run completed over observation [0.436477,2.08539],
with actual PML thickness 0.32, B=1.52 and b=0.68. This is boundary sensitivity
relative to one reference, not a convergence or strict no-contamination proof.

## Separate analysis entry point — 2026-11-18

Xiaodi requested English comments and a simpler run workflow. run_simulations
now has English annotations. Set shared parameters and REFERENCE_HALF_WIDTH
in fdtd_3d.py, then run src/fdtd/err_analysis.py directly. Its main derives dt
from CFL and runs only the PML/reference pair, with no ordinary run or GIF
export. It now saves one final native-Ez comparison PNG through plot_fields.py. Analysis T_end remains reference-bound-driven, not fdtd_3d.T_END.
Final fields are returned; time histories and errors are still pending.
The script entry point passed a small 12^3/18^3 custom-current check.

## Length-based PML paired runs — 2026-11-18

For Xiaodi, err_analysis.py now recomputes PML cells from fdtd_3d.PML_length.
run_simulations(B, dt) runs PML and reference to a common safe final time,
returning both results and the observation interval. Actual rounded PML
thickness determines the physical region. Small custom-current and zero-source
checks passed; full configured runs were not performed. This step stores only
final fields; time-history sampling and relative E/H errors are the next step.

## Dark slice style — 2026-11-14

Restored black zero-field slice backgrounds, with blue negative and orange
positive values. Titles, axes and colorbar labels are shorter; fixed symlog
colors and scaled arrows are retained. Spatial axes use meters under the
user's convention; time remains in solver units (1 m / vacuum light speed).
Rendered and visually inspected cached 50^3 frames in
`src/outputs/dark_preview/`; no new simulation or standard output regeneration.
The current independent 100^3/PML-15 source settings are preserved. The older
visibility verification below describes the previous style and run.

## Field animation visibility — 2026-11-14

Xiaodi requested clearer oscillations and vector lengths. Codex updated
only plotting behavior in src/fdtd/plot_fields.py: signed component slices
(default z), fixed symmetric-log colors, and explicitly labeled per-frame
square-root arrow lengths. Actual field amplitudes remain visible on the
colorbars and peak readout. Known-field E/H checks passed for signs, zero,
weak fields, direction reversal and arrow scaling. Full GIF export and
visual inspection passed. Source edits (50^3, phase 3*pi*CUSTOM_FREQUENCY*t) are preserved;
the amplitude changed from 10 to 100 during this task, with unknown authorship.
The final regeneration uses the amplitude-100 snapshot: 619 solver steps
to T=10, 620 GIF frames at 900x720, and a final PNG at 1500x1200. Standard
src/outputs/fdtd_3d_current.png/.gif now contain the improved views. Signed
early/late frames and the final PNG were inspected; finite E/H were checked.
Solver and analysis files are unchanged. Plotting/docs are saved locally;
source edits and generated GIF changes remain outside that commit.

## Normalized FDTD — 2026-11-14

Xiaodi authorized normalized units and a local Git commit. Codex updated
the four FDTD modules and their documentation on local main: epsilon=mu=1,
c=1/sqrt(mu*epsilon), T=10, custom-source duration 6, frequency 0.5 and
amplitude 1. All times, coordinates, sources and plot labels use consistent
normalized units. This is a new normalized example, not an equivalent
rescaling of the previous SI run. No push requested.
Historical numerical checks below used the units/settings stated there.

Verification passed: equivalent SI/normalized 12^3 PEC and PML runs agree
within 8e-16 relative error in E/H/charge; a nonunit medium (epsilon=4, mu=9)
uses c=1/6. Small PML/reference runs retain common spacing, time and the
physical region, agreeing within 3e-15 at early time. The 60^3 default
physics setup completed 743 steps to T=10 with finite fields and a physical
interior Gauss residual below 4.3e-15. E and H PNG/GIF exports were checked.
The full-grid verification animation samples every 20 steps (39 frames);
the saved code retains FRAME_EVERY=1. Verification plots are in the ignored
`src/outputs/normalized_verification/` directory. That earlier verification
retained the five-times plot scale; the visibility change above replaces it.
These checks validate consistent units and execution, not convergence or a
full-duration reference-error bound. Existing tracked GIF changes/deletions
remain outside the source/documentation commit.

## Physical domain convention — 2026-11-14

Xiaodi defines the physical domain as the interior enclosed by the inner
PML interfaces, excluding the absorbing PML cells. This is the region of
interest. Compare the small PML run and larger reference over this same
physical region, using matching native Yee positions, grid spacing and
physical time. Do not include PML cells in the error norm.

For a centered computational cube [-A,A]^3, spacing h and p PML cells per
side, the physical domain is [-b,b]^3 with b=A-p*h. Derive these bounds
from the current setup each time. The larger reference extends outside
this region while the comparison region stays fixed. The solver already
reports physical_bounds; fdtd_with_pml returns full-grid E/H, so
comparison cropping remains a future step.

## Minimal timing and PML run — 2026-11-14

At Xiaodi's request, `src/fdtd/err_analysis.py` has three simple functions.
`simulation_time(a,b,B,c,dt)` returns a grid-aligned stopping time with one
safety step plus the forward H half-step before the reflection-arrival bound.
`fdtd_with_pml(T,dt)` uses fdtd_3d's grid and PML parameters, always passes its
custom_current and returns the solver result dictionary with native E/H
tuples at T, physical bounds, grid/timing/material/PML information, and
physical_lengths=(Lx,Ly,Lz) in normalized length units excluding the PML.
It fixes the number of steps to preserve dt; the solver checks CFL and
already centers H in time.
T must be a positive integer multiple of dt, and PML_CELLS must be positive.
There are no plots, additional helper modules or automatic runs on import.
Previously verified a 50^3 run with the then-current PML-8 setting for 229 steps at
T=14.0923076923 ns and dt=0.0615384615385 ns. All six returned arrays are
finite and nonzero, with the expected native Yee shapes. The custom source
and PML are used even when both example selector flags are false. A separate
zero-current PML run preserves exactly zero E/H; invalid timing, disabled
PML and unstable CFL inputs are rejected. These checks validate this run
interface, not a new accuracy or reflection study.
The renamed function's returned information was checked on a 10x12x14
rectangular PML run: physical side lengths [1.2,2,3] m matched the inner
PML interfaces; grid/time information and full-grid E/H shapes were verified.

`fdtd_reference(pml_result,B)` runs on a larger centered cube without PML,
with PEC outer walls. It rounds the requested half-width B outward by whole
cells, contains the entire original computational cube, and preserves h,
dt, final time, material constants and custom_current. It rejects a box
too small for the existing safe-time condition. Returned physical_bounds
and physical_lengths retain the original region of interest; padding_cells
records the enlargement. Fields still cover the full reference grid.
Small 20^3/24^3 and 21^3/25^3 runs verified matching native Yee coordinates
and early physical-domain E/H agreement within 3e-15 relative difference.
This is an early-time consistency check, not a full-duration accuracy study.

## FDTD cleanup — 2026-11-14

Xiaodi requested removal of the error-analysis feature and all its project
files. Its script, tests, generated results and dedicated plot function
have been removed. The source/current settings, Yee solver and standard
PNG/GIF plotting remain. Earlier experiment records are historical in
TIMELINE.md; their deleted outputs are no longer available in this project.

The current solver includes PML and time-centered H. Older no-PML and
material statements below describe their historical observation dates.
No publication was requested.

## Current FDTD layout — 2026-11-06

This section supersedes earlier documentation-only/local-only FDTD statements
below. Xiaodi uploaded the FDTD project to `main` in commit `266b983` and then
explicitly requested exactly three files under `src/fdtd/`:
`fdtd_3d.py`, `plot_fields.py`, and `yee_solver.py`.
Codex flattened the nested source directory and removed its duplicated README,
math/API/pseudocode documents and tests from the active subtree. The proposal,
literature and shared collaboration documents remain in their existing places.
Run `python src/fdtd/fdtd_3d.py`; generated PNG/GIF files go to root `outputs/`.

Verification: the 14 existing tests were loaded from the external backup and
passed against the relocated modules. A separate 8 x 10 x 12, 0.2 ns entry-point
run exported readable PNG/GIF files to a temporary directory; a mocked export
checked the default root output path. Solver and plotting executable ASTs
were unchanged. These checks validate relocation and existing test problems,
not the physical accuracy of the currently edited DIY example.

Known inherited settings remain: MU0 includes `+0.1` and is not the vacuum
value; the DIY waveform includes a step and differs from its original smooth
pulse description. No PML, material map or exterior reconstruction was added.
Human owner: Xiaodi; Codex assisting; branch `main`. Earlier unrelated local
documentation edits remain outside this change's staged content.

## Current scope

**Beyond Computational Boundaries: Electromagnetic Field Reconstruction via
FDTD and Boundary Integrals**

[The supplied proposal](proposal/Proposal_xiaodi_guanlin.pdf) defines the
project: Maxwell equations in `[-1,1]^3` with a prescribed current; FDTD with
appropriate initial/boundary conditions; extraction of enclosing-surface
field data; and exterior reconstruction through a space-time Green identity.
Use larger-domain FDTD reference fields to measure accuracy, convergence,
reflection effects, stability over the test window, and computational cost.
Two-way FDTD–time-domain BIE coupling is further investigation.

The proposal contains the required title, members, background, computational
approach, success/failure measures, and four literature references.
Earlier local draft proposals are not included or substituted for this PDF.

## Publication decision

- On 2026-11-04, Xiaodi authorized publication **without any code files**.
- The latest organization request groups collaboration documents under
  `docs/` and reserves `src/` for all newly created project code. The source
  directory currently contains explanatory Markdown only.
  Local solver code, tests, scripts, notebooks, result files, and their Git
  history remain unpublished. Existing local work is preserved separately.
- The AI maintains `docs/TIMELINE.md`, including recording observed human edits.
  Humans review work and own the rules; they have no routine logging duty.
- No executable timeline checker, CI workflow, or numerical environment is
  included. Do not claim a fresh clone can run the local prototypes.

## Scientific milestones

1. Agree the prescribed-current test problem, units, initial data, geometry,
   observation window, error norms, and measurable acceptance targets.
2. Review the reference sections needed for the method and derive surface
   representation, normal/sign conventions, and causal history requirements.
3. Validate FDTD and tangential E/H transfer on an enclosing surface,
   accounting for Yee spatial/time staggering and boundary placement.
4. Implement and validate one-way **time-domain exterior reconstruction**
   against a sufficiently large reference grid including the target points.
5. Study grid/time-step/quadrature/history refinement, finite-time stability,
   runtime, and memory including surface histories. Do not assume a speedup.
6. If feasible, investigate two-way nonreflecting FDTD–BIE coupling separately.

These are planned milestones, not claims of implementation. Local prototypes
exist outside this shared repository; audit their accessible evidence before
counting them toward a milestone. A harmonic BEM demonstration does not by
itself complete transient reconstruction or time-domain coupling.

No deadline, task division, or numerical tolerance has been invented. Agree
these together. Failure indicators include error that does not decrease under
appropriate refinement, unexplained field growth, causal/sign inconsistency,
or cost comparisons that omit history storage.

## Task ownership and handoff

| Task | Human owner | Branch / files | State and next step |
| --- | --- | --- | --- |
| Make field GIFs readable | Xiaodi; Codex assisting | `main`; `src/fdtd/plot_fields.py`, output plots, docs | Implemented and verified; standard PNG/GIF regenerated at amplitude 100 |
| Normalize FDTD and save locally | Xiaodi; Codex assisting | `main`; `src/fdtd/`, READMEs, status and timeline | Implemented and verified for local Git save; no push authorized |
| Documentation-only collaboration setup | Xiaodi; Codex assisting | `main`; documents and proposal | Published and remote manifest verified; Guanlin accepts invitation |
| Group documents and establish source directory | Xiaodi; Codex assisting | `main`; root entry points, `docs/`, `src/README.md`, review configuration | Applied directly to main under Xiaodi's explicit instruction; [PR #1](https://github.com/markzhou694/capstone-computational-electromagnetic/pull/1) contains the original organization history |
| Allow human-authorized main updates | Xiaodi; Codex assisting | `main`; rules, collaboration guide, README, PR template, timeline; GitHub branch protection | Mandatory peer review removed at Xiaodi's direction; humans retain control over publication and rule changes |
| Test-problem and success-target agreement | Unassigned | To be claimed | Next scientific planning task |
| Literature/formulation notes | Unassigned | To be claimed | Read needed equations before implementation |

AI: replace an unassigned row when a human takes the task. Include the exact
branch, files/interfaces, current state, and next step; record the update in
the timeline. Local claims are not shared until pushed.

## GitHub setup

- Repository: `markzhou694/capstone-computational-electromagnetic` (public).
- Publication uses a separate documentation-only clone and fresh Git history.
  The initial upload was verified against its exact 11-file allowlist; no
  source code, executable tooling, result files, or earlier code commits
  were included. This new organization request changes where files belong,
  not the decision to keep the earlier local prototypes unpublished.
- Only `markzhou694` was listed as a collaborator at the latest check.
- Guanlin's verified account is `Lim-miL-Lim`. The write-access invitation
  has been sent with Xiaodi's explicit approval; Guanlin must accept it.
  Both human accounts are listed in CODEOWNERS.
- Main-branch policy, updated at Xiaodi's explicit direction: direct pushes
  to main are allowed when human-authorized. PRs and peer reviews are
  optional; there is no required code-owner or latest-push approval.
  Force pushes and deletion remain blocked, the remaining protections apply
  to admins, and PR conversations must be resolved. No CI checks are required.
  This replaces the initial mandatory second-person review policy. Inspect
  [live branch settings](https://github.com/markzhou694/capstone-computational-electromagnetic/settings/branches)
  for the active configuration rather than assuming files activate it.
- The reorganization and review-policy correction follow Xiaodi's direct
  instructions. AI may implement explicitly requested rule changes and must
  log the authorization; it still cannot make autonomous governance edits.

### Figure metadata update (2026-11-29)

Plot exports now include stored permittivity information. Variable-media results
persist a material caption based on sampled Yee-grid extrema; legacy results
without metadata are marked explicitly rather than labeled using current settings.
Fifteen archived-data presentation figure pairs were refreshed without FDTD solves.
Volume snapshots/animations require their next run because raw frames are not archived.

### Distant dipole verification (2026-11-29)

fdtd_dipole_check.py now also compares exterior reconstruction at (20,5,10)
with exact homogeneous dipole fields, reusing its FDTD sphere histories.
Coarse N48/N64 runs with 32x64 sphere samples gave about 2.09%/1.26%
relative time-L2 errors in E and H. These demonstrate a decreasing error,
not a completed convergence-order study. Default production settings remain unrun.

The dipole far-field benchmark now defaults to shared spectral/phase grid
planning (freq.PHASE_TOL_DEG, with an optional local override), using the
benchmark p_dot spectrum and L=RADIUS. Current 99%/1-degree settings select
90^3 cells; this production configuration has been planned but not run.
