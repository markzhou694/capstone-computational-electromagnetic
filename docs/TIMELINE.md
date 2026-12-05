# Project timeline

**Maintained by AI.** The AI records its own changes and reconciles observed
human changes; collaborators do not need to write routine entries.
Append only. Times are observation times with an explicit timezone.

This timeline begins with the shared documentation repository. Earlier local
prototype preparation remains in the separate local repository and was never
published. Its source files, results, and commits are not part of this history.
See COLLABORATION.md for the recording and correction procedure.

## 2026-11-04T23:34:45+00:00 | docs-bootstrap-20261104

- Changed by: Codex file edits, following Xiaodi Zhou's explicit documentation-only publication decision and AI-managed timeline requirement.
- Recorded by: Codex, working for Xiaodi Zhou (@markzhou694).
- Context: Initial main branch in an empty remote repository; new history with no parents from the local solver repository.
- Files: `.github/CODEOWNERS`, `.github/pull_request_template.md`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `COLLABORATION.md`, `LITERATURE.md`, `PROJECT_STATUS.md`, `README.md`, `TIMELINE.md`, `proposal/Proposal_xiaodi_guanlin.pdf`.
- Change and reason: Created collaborator README, shared human-owned rules, AI-maintained timeline/status procedure, literature notes, rule-review ownership, PR template, and a documentation allowlist. Copied the supplied proposal unchanged. Excluded all solver code, scripts, tests, workflows, notebooks, results and earlier local code commits. Replaced the earlier unpushed helper-script plan with AI responsibility during active sessions.
- Verification: Both GitHub account names verified. Guanlin write-access invitation sent (ID 341598819) after explicit human approval; acceptance is still required. File/history/link checks will be recorded before publication.
- Limitations: No background watcher or executable timeline checker is deployed. AI cannot inspect unsaved, inaccessible, or unpushed changes. Remote branch protection is applied after documentation publication; the settings link is in PROJECT_STATUS.md.
- Next: Audit the exact documentation manifest and fresh history, publish the approved documents, then apply and verify the review policy. Guanlin accepts the invitation.

## 2026-11-04T23:35:22+00:00 | docs-audit-20261104

- Changed by: Codex; validation record only.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Prepublication audit of the initial documentation-only main branch.
- Files: `TIMELINE.md`.
- Change and reason: Recorded the completed audit before the approved initial upload.
- Verification: Exactly 11 allowlisted documents/configuration/PDF files found and staged; all relative Markdown links resolve; the timeline names every published path; staged whitespace check passed. Proposal SHA-256 is 0403a164adc2dd67bdbe766813917b0f31de37b78f554a241ff3bcb1fa9885bd and matches the supplied PDF byte for byte. Ignore rules reject example Python, MATLAB, shell, notebook, workflow and result paths. The repository was cloned empty and contains no imported prototype history.
- Limitations: No numerical tests were run for this documentation-only change; no code is being published. Remote tree and branch settings still require post-upload verification.
- Next: Publish the approved initial commit, verify the remote manifest/history, then apply the human review policy.

## 2026-11-04T23:36:04+00:00 | docs-publication-20261104

- Changed by: Codex, completing the authorized documentation-only publication.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Initial published commit 92999bb4ef74d80630643ec0a86e614f2e769bfb; final documentation handoff on main.
- Files: `PROJECT_STATUS.md`, `TIMELINE.md`.
- Change and reason: Updated shared status to reflect successful documentation publication and recorded remote verification. The README explains every shared file, both-account onboarding, AI-owned timeline maintenance, human reviews, and visibility limits.
- Verification: Initial git push succeeded. GitHub's recursive main tree returned exactly the 11 approved documentation/configuration/PDF paths with no truncation. The root commit has no prototype ancestors. Local links and staged whitespace passed earlier checks. GitHub still lists Lim-miL-Lim's write invitation as pending. Existing local prototype code/results remain separate and unpublished, with their public remote removed.
- Limitations: Guanlin must accept the invitation before write access and owner reviews work. No background AI service or CI has been installed. The final administrative step applies and reads back the main-branch protection policy; its live state is available through the settings link rather than inferred from this file.
- Next: Apply the agreed branch protection after this final setup commit. Guanlin accepts the invitation; both collaborators start future sessions with the README prompt and review each other's PRs.

## 2026-11-04T23:48:25+00:00 | organize-docs-src-20261104

- Changed by: Codex, implementing Xiaodi Zhou's explicit request to group shared files, add src, and direct AI code there.
- Recorded by: Codex, working for Xiaodi Zhou (@markzhou694).
- Context: xiaodi/organize-docs-src, based on f61b79033325148a5336573e95399c46d8ad4b6a; governance path and source-location edits are directly human-requested and still require the other human's review.
- Files: `.github/CODEOWNERS`, `.github/pull_request_template.md`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `COLLABORATION.md`, `LITERATURE.md`, `PROJECT_STATUS.md`, `README.md`, `TIMELINE.md`, `docs/COLLABORATION.md`, `docs/LITERATURE.md`, `docs/PROJECT_RULES.md`, `docs/PROJECT_STATUS.md`, `docs/TIMELINE.md`, `docs/proposal/Proposal_xiaodi_guanlin.pdf`, `proposal/Proposal_xiaodi_guanlin.pdf`, `src/README.md`.
- Change and reason: Moved the full shared rules to docs/PROJECT_RULES.md and grouped collaboration, literature, status, timeline, and proposal under docs/. Kept root README and minimal AGENTS/CLAUDE entry points for discovery. Added src/README.md and instructions that all new project code belongs under src/. Updated links, ignore rules, ownership patterns, status, and PR checklist. Existing local prototype code and its history were not imported. Old paths listed here document the moves; earlier timeline entries retain their original paths and wording.
- Verification: All relative Markdown links resolve. The previous timeline is retained byte for byte as a prefix; the literature file and proposal PDF are unchanged. Ignore-rule checks allow future Python, MATLAB, tests, scripts, and notebooks under src, while rejecting code at root/docs and ignoring credentials, caches, and generated results. No implementation files were introduced. Both humans remain owners of the moved canonical rules. git diff HEAD --check passed.
- Limitations: This is an organization/documentation change; src currently contains explanatory Markdown only, so no numerical tests were needed. Main requires the other human's approving review. Guanlin's collaborator permission was still read at the start of this task; write access depends on accepting the invitation.
- Next: Publish this task branch and open a PR; the other human reviews and approves it before merge. Future coding tasks place source files under src and AI records changes in docs/TIMELINE.md.

## 2026-11-04T23:49:08+00:00 | organize-docs-src-pr-20261104

- Changed by: Codex; PR handoff metadata.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: xiaodi/organize-docs-src at 4445e0602da687542b237874a628525c2a51857b; PR https://github.com/markzhou694/capstone-computational-electromagnetic/pull/1.
- Files: `docs/PROJECT_STATUS.md`, `docs/TIMELINE.md`.
- Change and reason: Linked the published reorganization PR from the shared task status so both AI accounts and humans can find the work awaiting review.
- Verification: Task branch push succeeded; GitHub returned PR #1 open and unmerged with the expected base and head. Earlier timeline content remains unchanged; only status/link and this appended record change in this handoff.
- Limitations: Protected main still requires the other human's approval; no merge or protection bypass has been performed.
- Next: Guanlin reviews PR #1 and approves it before merge. Continue to store newly created source code under src/ after this organization is adopted.

## 2026-11-05T00:06:37+00:00 | direct-main-authorization-20261104

- Changed by: Codex, implementing Xiaodi Zhou's explicit instruction to change main directly after he rejected mandatory second-person approval.
- Recorded by: Codex, working for Xiaodi Zhou (@markzhou694).
- Context: Main was fast-forwarded locally from f61b79033325148a5336573e95399c46d8ad4b6a to the prepared organization history ending at 34fe886f1234a9b4fd21651fa5194623e1150a90. This includes the paths already recorded in organize-docs-src-20261104 and organize-docs-src-pr-20261104. PR #1 had been closed and its branch deleted; at Xiaodi's request, Codex restored that exact branch head and reopened the PR, without changing file content.
- Files: `.github/pull_request_template.md`, `README.md`, `docs/COLLABORATION.md`, `docs/PROJECT_RULES.md`, `docs/PROJECT_STATUS.md`, `docs/TIMELINE.md`.
- Change and reason: Replaced mandatory two-person review with optional peer review and human-authorized direct main updates. A human may explicitly instruct a specific rule change; AI still cannot change governance on its own. Updated the README, procedure, checklist, and status consistently. The responsible human retains publication/merge authority. Earlier timeline entries remain unchanged; their mandatory-review next steps are superseded by this decision.
- GitHub setting: Removed main's required-pull-request-review requirement at Xiaodi's explicit direction. Readback confirmed required_pull_request_reviews is null; admin enforcement and conversation resolution remain enabled, and force pushes and branch deletion remain disabled.
- Verification: All local relative Markdown links resolve. Existing timeline content is retained byte for byte as a prefix. Literature and supplied proposal bytes are unchanged. All existing commits contain documentation/configuration/PDF files only; the current tree has 13 tracked files, src contains only README.md, and no nonignored untracked files are present. Whitespace checks passed for the policy edits. No solver code, scripts, workflows, outputs, or old prototype history are imported.
- Limitations: No numerical tests were run because this change contains no implementation. GitHub settings authenticate accounts, not human versus AI actions. Remote publication of this final record still requires the authorized push and readback.
- Next: Commit and push these prepared changes directly to main, then verify the remote commit/tree and PR state. Future work follows the updated human-controlled workflow; AI continues timeline maintenance.


## 2026-11-06T01:23:58-05:00 | fdtd-three-file-layout-20261106

- Changed by: Codex following Xiaodi's explicit request for exactly `src/fdtd/fdtd_3d.py`, `src/fdtd/plot_fields.py`, and `src/fdtd/yee_solver.py`, confirmed twice with the target tree.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context and reconciliation: `main` starts at `266b983`; Xiaodi supplied terminal output showing his successful commit/push of the nine-file FDTD project. Remote fetch matched HEAD and no open PRs were returned. Five pre-existing unstaged documentation changes were observed: `README.md`, `docs/PROJECT_RULES.md`, `docs/PROJECT_STATUS.md`, `docs/TIMELINE.md`, `src/README.md`. Earlier timeline records explain much of that local work; authorship of any unrecorded edits is not inferred. The rule file remains untouched; prior status/timeline edits are preserved locally but excluded from this commit. README updates now reflect the requested active code location.
- Files: moved `src/fdtd/src/fdtd_3d.py`, `src/fdtd/src/plot_fields.py`, `src/fdtd/src/yee_solver.py` to `src/fdtd/fdtd_3d.py`, `src/fdtd/plot_fields.py`, `src/fdtd/yee_solver.py`. Removed `src/fdtd/README.md`, `src/fdtd/docs/API.md`, `src/fdtd/docs/MATHEMATICS.md`, `src/fdtd/docs/PSEUDOCODE.md`, `src/fdtd/src/tests/test_api.py`, `src/fdtd/src/tests/test_fdtd_3d.py` from the active subtree. Updated `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`, and this timeline.
- Change and reason: removed nested source/docs/tests structure so the FDTD folder has only three Python files. Replaced references to removed API documents with function docstrings. Adjusted default output location to repository-root `outputs/` after moving the entry point. Original settings/current equations and solver/plot calculations were retained.
- Preservation: the complete previous FDTD folder, original local documentation and unstaged patch were saved and checked under `/Users/mark/Desktop/course_note/computational_elemag/capstone_fdtd_backup_20261106_012149` outside the repository. The original sibling `capstone_code/` and shared proposal/literature/governance files remain separate.
- Verification: all 14 existing tests loaded from the backup passed against the relocated imports; driven-mode convergence orders were 2.00116225 and 2.00029525, relative Gauss residual 5.503167e-16. Solver/plot executable ASTs were unchanged after excluding docstrings. A small 8 x 10 x 12, 0.2 ns entry-point run exported PNG/GIF files, both verified with Pillow; a mocked export confirmed the root default output directory. Exact three-file active directory checked. Smoke artifacts: `/var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/capstone-flat-smoke-f67c6t9w`.
- Limitations: inherited MU0 has `+0.1`, so it is not the vacuum constant; inherited DIY waveform has a step and its original smooth-pulse description is stale. This organization task does not change those settings or establish physical accuracy of the editable example. Tests/docs remain available in history/backup, but are no longer part of this FDTD subtree.
- Next: publish this cleanup on the existing main branch and verify the remote FDTD tree has exactly the three requested files; Xiaodi should edit this repository copy for future uploads.

## 2026-11-13T15:46:57-05:00 | reference-planning-start-20261113

- Changed by: Authorship of inherited code/output changes is unknown; Codex records them and starts Xiaodi's authorized conversion task.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`. Xiaodi requested planning discussion first, then explicitly authorized coding domain/time conversions in `error_analysis.py` and asked how to handle E/H time staggering.
- Files: Observed `src/fdtd/fdtd_3d.py`, `src/fdtd/yee_solver.py`, `src/fdtd/plot_fields.py`, `src/outputs/fdtd_3d_current.gif`; updated `docs/PROJECT_STATUS.md` and `docs/TIMELINE.md`.
- Reconciliation: Commits `512710e`, `86a1b9b`, and `dca455d` contain PML solver/driver, plotting, and output work since the last log. Current unstaged changes set 90 cells per axis, E plotting, a changed custom waveform, MU0 to `4*pi*1e-9`, and a changed GIF. EPSILON0 preserves wave speed C0. No authorship is inferred from commits. These changes are preserved.
- Verification: Inspected required project records, current files, status, staged/unstaged diffs and recent commits. Staging is empty. Git fetch failed with DNS resolution of github.com; connected GitHub search returned no open PRs. Confirmed `magnetic_at_e_time` already synchronizes callback/returned H with E using an output-only prediction and average.
- Limitations: No current field-accuracy claim. Geometric travel-time planning cannot prove exactly zero discrete FDTD boundary influence; later comparisons with a still larger reference are required.
- Next: Implement and check conservative conversions locally, retaining all plotting in `plot_fields.py` and preserving the existing source and solver.

## 2026-11-13T15:50:19-05:00 | reference-planning-implemented-20261113

- Changed by: Codex, implementing Xiaodi's authorized conversion functions.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`; continuation of reference-planning-start-20261113. No commit or push performed.
- Files: Added `src/fdtd/error_analysis.py` and `src/tests/test_error_analysis.py`; updated `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`, and `docs/TIMELINE.md`.
- Change and reason: Added CFL/time-grid planning, source-face-sample round-trip bounds, strict downward rounding of sample times, and outward integer-cell padding independently on six faces. Default margin is one timestep plus dt/2 for the existing synchronized H output. Source support is an explicit enclosing box; the CLI requires a declared sphere radius. The CLI imports current example settings without changing them and prints a plan without solving or plotting. Existing `fdtd_3d.py`, `yee_solver.py`, `plot_fields.py`, and output files were not edited by this change.
- Verification: `python3 -B -m unittest discover -s src/tests -p test_error_analysis.py -v` passed all 10 tests. Checks include strict equality exclusion, off-center geometry, anisotropic grid alignment and minimal sufficient padding, invalid inputs, actual full-3D small/enlarged solves with matching times and matching central E/H fields, and second-order magnetic time centering for Ez=x*cos(t), Hy=sin(t), mu=1. `python3 -B src/fdtd/error_analysis.py --source-radius 0.25` used the current 90^3, 12 ns, CFL=0.8 settings: 351 steps, dt=0.034188034188 ns; 61 padding cells per side, 212^3 reference over [-2.35555556,2.35555556]^3; first reflected-arrival bound 12.1380267975 ns; reserve 0.0512820512821 ns; last permitted fixed-dt sample index 353 at 12.0683760684 ns. Requested simulation remains 12 ns.
- Limitations: The full 212^3 comparison has not run. Continuum travel time and rounding do not establish a discrete reflection tolerance. The default one-step margin is adjustable, not a measured numerical-contamination bound. Solver dt is recomputed if its requested end time changes; callers must check timing again. Remote fetch remains unavailable due to DNS; no open PRs were returned by the connector. Full-tree whitespace checking reports only the pre-existing trailing space in `src/fdtd/yee_solver.py:14`, which is preserved.
- Next: Discuss and implement the actual field-error comparison, verify agreement with a still larger reference, and keep every plotting function in `plot_fields.py`.
- Handoff checks: New Python files parse and contain no trailing whitespace; changed documentation links resolve and scoped `git diff --check` passes. Reconciliation clarification for reference-planning-start-20261113: 90 cells per axis was already committed; the observed unstaged edit to that assignment changes whitespace only.

## 2026-11-13T16:05:51-05:00 | shared-fdtd-setup-start-20261113

- Changed by: Codex, following Xiaodi's report of the required-radius CLI error and explicit instruction that fdtd_3d setup must be accessible to error_analysis.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`. The interrupted preceding turn only inspected files; no implementation changes were made there. Current pending source, solver, output, documentation and analysis changes match the preceding records; staging remains empty. Remote fetch was already unavailable due to DNS in this ongoing task.
- Files: Planned `src/fdtd/fdtd_3d.py`, `src/fdtd/error_analysis.py`, `src/tests/test_error_analysis.py`, `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`; appended this `docs/TIMELINE.md` record.
- Change and reason: Share the run settings and active source geometry from fdtd_3d, make no-argument analysis work, and avoid a second copy of the source setup. Preserve the existing source equations, numerical settings, solver and plots.
- Verification: Re-read current source/analysis/tests and project instructions; captured pre-change custom/pulse source arrays in `/private/tmp/fdtd-source-before-shared-20261113.npz` using Xiaodi's sci Python interpreter for a later exact comparison.
- Next: Implement shared setup access, run the user's no-argument command, and verify source behavior and numerical planning checks.

## 2026-11-13T16:07:53-05:00 | shared-fdtd-setup-complete-20261113

- Changed by: Codex, following Xiaodi's explicit shared-setup instruction.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`; no commit, push, or output regeneration.
- Files: Updated `src/fdtd/fdtd_3d.py`, `src/fdtd/error_analysis.py`, `src/tests/test_error_analysis.py`, `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`, and `docs/TIMELINE.md`. Preserved the previously observed solver/material edit and GIF.
- Change and reason: Moved DIY source constants to the shared CUSTOM_* setup in fdtd_3d. Added get_simulation_settings() for both the normal driver and analysis, and get_source_bounds() for the selected source geometry. Analysis now works without arguments and returns the shared settings with its plan. Optional CLI geometry overrides affect the plan only; no duplicate source defaults are kept in analysis. The pulse branch uses SOURCE_CENTER/RADIUS and rejects infinite spatial support for travel-time planning. All plotting remains in plot_fields.py.
- Verification: Ran the no-argument analysis with `/Users/mark/miniconda3/envs/sci/bin/python -B` successfully; it read the current 0.25 m support and retained the previously calculated 212^3 plan. All 14 tests passed with that interpreter, including propagation of edited grid/time/PML/source settings, pulse selection, the no-argument entry point, and override isolation. Compared custom and pulse outputs at 8 times on 9x7x5 spatial samples with saved pre-change arrays: exact equality for both sources.
- Limitations: The full large-domain field-error experiment remains under discussion; this task only fixes shared setup and the planning entry point. A changed source spatial equation must retain correct support metadata. No numerical-accuracy claim is inferred from the source-preservation check. Remote access limits remain as recorded at task start.
- Next: Xiaodi can run error_analysis.py directly and edit the setup once in fdtd_3d.py. Continue discussing the actual reference-field comparison.

## 2026-11-13T16:12:37-05:00 | field-error-plots-start-20261113

- Changed by: Codex, following Xiaodi's explicit request for actual error plots and editable constants like fdtd_3d, with plotting functions in plot_fields.py.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`; this authorizes the previously discussed field comparison. Existing shared-setup, source, solver/material, GIF and documentation edits are preserved; staging remains empty. Remote fetch was unavailable earlier in this ongoing task.
- Files: Planned `src/fdtd/error_analysis.py`, `src/fdtd/plot_fields.py`, `src/fdtd/yee_solver.py`, `src/tests/test_error_analysis.py`, `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`; appended `docs/TIMELINE.md`.
- Change and reason: Replace the planning-only default with full 3D small/reference simulations, optionally a further reference check, matched Yee/time samples, numerical error histories, and plots. Put analysis controls at the top of error_analysis, keep source/run setup shared, and put all plotting in plot_fields.
- Verification: Re-read current code and instructions, inspected current status/diffs and disk availability. Hardware sysctl reads were denied; no machine-memory assumption is made. Plan to stage cropped field snapshots on disk to avoid retaining full time histories in RAM.
- Next: Implement the numerical comparison and rendering, verify with small controlled cases, then run the actual configured example and inspect its plots.

## 2026-11-13T16:26:24-05:00 | field-error-plots-complete-20261113

- Changed by: Codex, implementing Xiaodi's full comparison/plotting request.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`; no staging, commit, push, or external messages. The earlier source setup, material edit and original GIF remain preserved.
- Files: Updated `src/fdtd/error_analysis.py`, `src/fdtd/plot_fields.py`, `src/fdtd/yee_solver.py`, `src/tests/test_error_analysis.py`, `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`, and `docs/TIMELINE.md`. Generated local ignored `src/outputs/error_analysis/error_history.png`, `src/outputs/error_analysis/field_comparison.png`, `src/outputs/error_analysis/field_comparison.gif`, `src/outputs/error_analysis/error_data.npz`, and `src/outputs/error_analysis/error_metadata.json`.
- Implementation: Analysis now runs all simulations and exports plots by default. Top-level constants control time override, sample stride/interior margin, extra reference padding, further-reference check/tolerance, field/component, slice/probe, snapshot time, GIF and output location. Driver source/grid/material/PML setup is reused. Explicit solver `time_steps` enforces one dt across grids while retaining original automatic stepping by default. Original Yee components are cropped at matching locations; discrete E/H L2 differences are normalized separately by peak reference norms over sampled times. Cropped snapshots are staged on disk and cleaned up. Every spatial display average, plot and animation function is in plot_fields.py. PEC-only small-domain planning is also supported by excluding its outermost cells.
- Verification: All 18 tests passed with `/Users/mark/miniconda3/envs/sci/bin/python -B -m unittest discover -s src/tests -p test_error_analysis.py -v` and temporary MPLCONFIGDIR. Tests include signed norms, shared settings, geometric/temporal rounding, reference sampling, fixed-step/default bitwise equality, unstable-step rejection, manufactured H convergence, actual small/reference/check solves, PNG/GIF/NPZ/JSON export, and snapshot cleanup. After metadata reporting was extended, the full export test and then all 18 tests passed again.
- Full configured experiment: Ran the no-argument script with the same sci interpreter. Small 90^3 PML-8 grid, reference 228^3 PEC, and check 244^3 PEC; original h=2/90 m, T=12 ns, 351 shared updates, dt=0.034188034188 ns, 37 frames at stride 10 plus endpoints. Reference reflection-time lower bounds were 13.3240324693 and 14.5100381411 ns. Source equations, medium and source settings stayed as in fdtd_3d. Observed solve wall times: 21.2472 s small, 209.1779 s reference, 267.0256 s check.
- Measured results: Peak normalized E/H errors = 5.607674646854311e-5 / 9.527104987900361e-5. Peak reference changes = 1.6377009253045247e-13 / 1.9033807477211704e-13; reference-change/measured-error ratios = 2.920463522653212e-9 / 1.997858478665352e-9. Both reference changes pass the configured 1e-6 diagnostic tolerance. NPZ arrays are finite; independently recomputing normalization exactly matches saved errors. Source/analysis constants and actual plot positions were added to the completed run's JSON after a metadata-only reporting extension; no fields or error arrays were changed.
- Artifact review: Visually inspected the 1650x1050 error-history PNG and 1800x600 field-comparison PNG; labels/scales and small/reference/difference panels are readable. Pillow verified the 1080x360 GIF has 37 frames. No temporary Yee snapshot directory remains. Changed-file syntax/whitespace and documentation links were checked; the unrelated pre-existing solver constant trailing space is retained.
- Limitations: These are sampled boundary/domain sensitivity measurements, not total field accuracy. Shared spatial/time/source-resolution errors, including the existing custom waveform's resolution issues, are not tested by changing only the box. Very small reference differences do not mathematically prove zero discrete boundary influence. The reference threshold is adjustable and advisory. Remote access limits remain as recorded earlier.
- Next: Xiaodi edits the analysis constants and reruns error_analysis.py to regenerate these artifacts; further numerical studies can reuse this workflow.

## 2026-11-13T21:51:29-05:00 | math-readable-analysis-start-20261113

- Changed by: Codex, following Xiaodi's request to make error_analysis.py simpler and put the mathematics ahead of software bookkeeping.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`; prior pending changes and generated default outputs are preserved. No staged changes or new local commits. This is a readability refactor, not a new numerical method.
- Files: Planned `src/fdtd/error_analysis.py`, a supporting `src/fdtd/error_analysis_helpers.py`, `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`, and this `docs/TIMELINE.md`.
- Change and reason: Keep editable controls, sampling-domain/time formulas and the mathematical comparison sequence in the main file. Move validation, Yee indexing, temporary snapshots, progress reporting and output metadata into a plainly named helper module. Keep all plots in plot_fields.py and retain the shared fdtd_3d setup.
- Verification baseline: Saved the pre-refactor file and generated actual small PML and PEC comparison outputs on a rectangular 12x14x16 grid at 5 ns under `/private/tmp/capstone-error-readability-before/`. These provide numerical before/after evidence without overwriting the completed 90^3 experiment.
- Next: Refactor, compare every saved numerical array with these baselines, and rerun the existing tests.

## 2026-11-13T21:57:55-05:00 | math-readable-analysis-complete-20261113

- Changed by: Codex, implementing Xiaodi's request to make the mathematics easier to read.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local `main` at `dca455d`; no staging, commit, push, or external messages. Existing source/solver/material/plot edits and the saved full-size experiment remain preserved. Remote fetch failed due to DNS at task start; the GitHub connector returned no open PRs.
- Files: Refactored `src/fdtd/error_analysis.py`; added `src/fdtd/error_analysis_helpers.py`; updated `README.md`, `src/README.md`, `docs/PROJECT_STATUS.md`, and this `docs/TIMELINE.md`. No solver, source, plotting, or test changes in this readability task.
- Change and reason: Reduced the main analysis file from 487 to 253 lines. Its opening formulas identify A, a, b, B, the source-wall-sample travel time, time reserve and normalized error. The code exposes CFL time selection, b=A-trim*h, six-face return bounds, strict integer rounding and the discrete Yee norm, followed by a five-step run_analysis workflow. Validation, snapshot storage, indexing, progress and metadata export are in one helper module. Plotting remains in plot_fields.py; settings remain shared with fdtd_3d. The equivalent strict rounding expression ceil(limit/dt)-1 replaces floor(nextafter(limit/dt,-inf)).
- Verification: All 18 existing tests passed after the final computational changes with Xiaodi's sci Python interpreter and temporary MPLCONFIGDIR. Repeated the pre-refactor 12x14x16, 5 ns pulse-source experiment for both PML-2 and PEC-only small domains, each with reference and enlarged-check runs. Every one of the 14 NPZ arrays in each case exactly matched the pre-refactor result; all JSON metadata matched except measured runtimes. Evidence is in `/private/tmp/capstone-error-readability-before/` and `/private/tmp/capstone-error-readability-after/`. Parsed both Python files, checked their whitespace and updated documentation links, and ran scoped git diff --check successfully.
- Limitations: The earlier 90^3/228^3/244^3 experiment was not rerun or overwritten. The refactor preserves the tested numerical comparisons; these measure boundary/domain sensitivity, not common mesh/source discretization error. The travel-time calculation is a continuum bound supplemented by the numerical larger-reference check.
- Next: Read the formulas at the top of error_analysis.py and the numbered run_analysis workflow. Edit its existing constants and run the same entry point to regenerate comparisons.

## 2026-11-13T23:07:15-05:00 | analysis-driver-style-start-20261113

- Changed by: Codex, following Xiaodi's request that error_analysis.py look as clean as fdtd_3d.py.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d, staging empty; existing pending edits preserved. Fetch failed due to DNS; the GitHub connector returned no open PRs.
- Observed changes: The current fdtd_3d.py uses CUSTOM_DIRECTION=(1,1,1) and phase=2*pi*f0*t_ns*sin(2*pi*t_ns/duration_ns), unlike the earlier recorded custom-source experiment. Authorship and intent are not inferred. This task preserves that file and its source equations; earlier full-size results describe the earlier source, not this changed setup.
- Files: Planned src/fdtd/error_analysis.py, src/fdtd/error_analysis_helpers.py, README.md, src/README.md, docs/PROJECT_STATUS.md, and this docs/TIMELINE.md.
- Change and reason: Follow the example driver's Parameters / Equations / Run and export structure. Keep controls and a concise mathematical guide in the entry point; organize geometry, timing, field comparison and export in the existing helper, without adding modules.
- Verification baseline: Backed up both analysis modules and fdtd_3d.py; ran the current custom and pulse sources with PML-2 and PEC-only small boxes on 12x14x16 grids at 5 ns, each with larger references. Saved data under /private/tmp/capstone-analysis-driver-style/before/. Captured hashes of solver/source/plot files and the existing full-size output artifacts.
- Next: Refactor and verify exact numerical agreement, existing tests and preservation of the source and saved large-run artifacts.

## 2026-11-13T23:09:22-05:00 | analysis-driver-style-complete-20261113

- Changed by: Codex, implementing Xiaodi's request to match fdtd_3d.py's readable experiment-driver style.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; no staging, commit, push or external messages. Existing unrelated work preserved. Remote fetch remains unavailable due to DNS; connector search returned no open PRs.
- Files: Updated src/fdtd/error_analysis.py, src/fdtd/error_analysis_helpers.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md. No added modules or changes to source equations, solver, plotting, tests or existing full-size outputs.
- Change and reason: The 119-line entry point mirrors fdtd_3d.py with Parameters, Comparison equations, and Run and export sections. A short run_analysis calls prepare_comparison, compare_fields and save_analysis. The main mathematical guide states the sample cube, reference-size inequality, return time, strict rounding, half-step reserve and norm. The existing helper holds the implementation in geometry/time, field comparison, export, and input-check sections. Existing mathematical functions remain importable from the entry point; controls, outputs and shared setup behavior are retained.
- Verification: All 18 existing tests pass with the sci interpreter, including actual PNG/GIF/data generation. Before/after current custom and pulse source cases, each with PML-2 and PEC-only small domains on 12x14x16 grids at 5 ns plus enlarged references, exactly match all 14 NPZ arrays per case. Metadata matches except measured runtimes. Evidence is under /private/tmp/capstone-analysis-driver-style/before/ and after/. SHA-256 comparisons confirm fdtd_3d.py, yee_solver.py, plot_fields.py and the saved full-size error artifacts are unchanged. Both edited modules parse and pass whitespace checks; updated documentation links and scoped git diff --check pass.
- Limitations: This verifies refactoring equivalence for these cases, not a new accuracy study. The large experiment was not rerun. Status now distinguishes its older source from the currently observed source changes recorded at task start.
- Next: Xiaodi can edit the Parameters section and run error_analysis.py as before; the detailed formulas and calculations are available in the helper when needed.

## 2026-11-13T23:48:51-05:00 | simple-analysis-rewrite-start

- Changed by: Codex, following Xiaodi's explicit request to delete the existing error analysis and helper and replace them with straightforward code using fdtd_3d.custom_current.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; staging empty; source/solver/GIF and prior plot changes preserved. Fetch failed due to DNS; connector returned no open PRs.
- Files: Planned replacement src/fdtd/error_analysis.py, deletion src/fdtd/error_analysis_helpers.py, adaptation src/tests/test_error_analysis.py, small plot documentation update src/fdtd/plot_fields.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md.
- Change and reason: Use one explicit cubic-domain experiment with the custom current directly, recognizable domain/time formulas, raw Yee differences, and plots in plot_fields. Remove the generic case-planning/helper interfaces rather than hiding them behind a short wrapper.
- Verification baseline: Backed up the superseded analysis/helper/test modules under /private/tmp/capstone-simple-analysis-rewrite/. Generated custom-current 12^3, 5 ns PML-2 and PEC comparison baselines there, with extra reference/check padding 2 cells. Saved hashes of fdtd_3d.py, yee_solver.py, plot_fields.py and existing default artifacts. The current source matches the newer form recorded in the preceding task; no additional source change is inferred.
- Next: Write the single-file replacement, remove the helper, adapt numerical checks and compare with the recorded baselines.

## 2026-11-13T23:52:08-05:00 | simple-analysis-rewrite-complete

- Changed by: Codex, carrying out Xiaodi's explicit deletion/replacement request.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; no staging, commit, push or external messages. Prior unrelated edits remain preserved; remote fetch failed due to DNS and connector search returned no open PRs.
- Files: Replaced src/fdtd/error_analysis.py and src/tests/test_error_analysis.py; deleted src/fdtd/error_analysis_helpers.py. Updated the producer-name docstring in src/fdtd/plot_fields.py, plus README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md. Source and solver code were not changed.
- Change and reason: Replaced the old generic analysis/helper with one 202-line direct cubic experiment. It explicitly passes fdtd_3d.custom_current, reads the shared grid/material/PML setup, calculates h, b, B, dt and the strict last safe step, crops six Yee components with explicit slices, runs the three boxes in one loop and subtracts fields directly. It uses one small norm function and temporary snapshots to keep RAM bounded. All rendering remains in plot_fields.py. Constants remain editable; source selection, rectangular-box planning and generic helper APIs have been removed. A further reference check is always run, and its measured differences are printed/plotted.
- Verification: Eight adapted tests passed using the sci interpreter, including direct custom-current use when USE_CUSTOM_CURRENT=False, actual three-domain PNG/GIF/NPZ/JSON export, manufactured matching Yee coordinates, strict rounding equality, signed norms, solver fixed-step/CFL behavior and second-order magnetic time centering. For 12^3, 5 ns custom-current PML-2 and PEC cases with 2 extra cells at each reference stage, all 14 NPZ arrays per case exactly match pre-rewrite baseline arrays. Evidence: /private/tmp/capstone-simple-analysis-rewrite/before/ and after/. Measured PML E/H peak differences were approximately 0.02470744/0.02520338, with reference changes 3.33690394e-10/2.27266982e-10. PEC differences were approximately 0.04601378/0.04512760, with reference changes 8.55019641e-12/5.82160025e-12.
- Artifact and preservation checks: Inspected the generated small-run history and field-comparison PNGs; labels/panels are readable. The test verified GIF frame count and snapshot cleanup. SHA-256 checks confirm fdtd_3d.py, yee_solver.py and saved default artifacts are unchanged; plot_fields differs only by the documented producer name. Syntax, whitespace, documentation links, helper deletion and absence of imports from the removed module were checked.
- Limitations: The replacement intentionally supports centered cubic equal-spacing grids and the declared compact custom source. The travel-time estimate is a continuum bound checked numerically using the larger reference, not proof of zero discrete contamination. The 90^3 full-size run was not rerun or overwritten. These experiments do not measure common mesh/source discretization error.
- Next: Edit the current in fdtd_3d.py and the few analysis constants, then run error_analysis.py to regenerate its plots/data.

## 2026-11-14T00:24:39-05:00 | minimal-analysis-controls-start

- Changed by: Codex, following Xiaodi's request to keep only necessary analysis controls.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; existing edits preserved. No publication authorized.
- Files: Planned src/fdtd/error_analysis.py, src/fdtd/plot_fields.py, src/tests/test_error_analysis.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md.
- Change and reason: Retain sampling stride and one reference-padding increment. Reuse fdtd_3d stopping time/field/GIF speed, fix the existing 1.5 dt reserve, derive the sample interior from PML, and use fixed plotting defaults. Merge the two equal extra-padding settings to preserve default reference sizes; remove duplicate overrides and output switches.
- Verification baseline: Backed up edited modules and generated current custom-source 12^3 PML/PEC comparison artifacts with 5 ns and 2-cell reference increments under /private/tmp/capstone-analysis-minimal-controls/before/. Captured protected-file hashes.
- Next: Simplify controls, run numerical/export checks and compare the saved arrays.

## 2026-11-14T00:26:06-05:00 | minimal-analysis-controls-complete

- Changed by: Codex, implementing Xiaodi's request to retain only necessary controls.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; no staging, commit, push or external messages. Remote fetch failed due to DNS; connector returned no open PRs. The pre-existing fdtd_3d_current.gif is now 6883944 bytes, differing from the earlier observed working-file size; authorship is unknown and it was not edited in this task.
- Files: Updated src/fdtd/error_analysis.py, src/fdtd/plot_fields.py, src/tests/test_error_analysis.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md.
- Change and reason: The analysis parameter block contains only SAMPLE_EVERY=10 and REFERENCE_PADDING=8. The latter merges the previous equal extra-reference/check increments while retaining the default domain sizes. Stopping time follows fdtd_3d; reserve is fixed at 1.5 dt; trim follows PML width with one-cell minimum. Plot sampling defaults remain z/xy/0/(0.4,0,0), with the same PNG/GIF output and standard folder. Removed the time override, interior-margin setting, adjustable safety count, separate padding counts, separate plot constants, animation switch and output-directory constant. The plotting function now supplies its previous default sample arguments; no solver or source changes.
- Verification: Eight tests passed, including equality rounding under the fixed reserve and actual custom-current three-domain export. Current custom-source 12^3, 5 ns PML/PEC runs with 2-cell reference increments matched all 14 arrays exactly, and metadata, both PNGs and the GIF were byte-for-byte identical before/after. Evidence: /private/tmp/capstone-analysis-minimal-controls/before/ and after/. Protected-file hashes confirmed source, solver and saved default outputs were preserved. Syntax, whitespace, documentation links, exactly two top-level controls and removal of obsolete control references were checked; scoped git diff --check passed.
- Limitations: No new field-accuracy study or full 90^3 run was performed. The defaults preserve the tested calculations; centered-cube/custom-support assumptions remain.
- Next: Change SAMPLE_EVERY or REFERENCE_PADDING for the comparison; edit shared physics/time/E-H display settings in fdtd_3d.py.

## 2026-11-14T00:30:07-05:00 | final-time-comparison-start

- Changed by: Codex, following Xiaodi's request for substantially simpler code and readable saved plots; Xiaodi explicitly selected final-time field comparison instead of time histories.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; existing edits preserved; no publication authorized. Fetch failed due to DNS. The current fdtd_3d grid is 50^3, while existing error-analysis output metadata still describes 90^3. Authorship of the intervening grid edit is not inferred; the 50^3 setup will be preserved and used.
- Files: Planned src/fdtd/error_analysis.py, src/fdtd/plot_fields.py, src/tests/test_error_analysis.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md, plus new root-level src/outputs/error_analysis PNG/PDF/CSV artifacts.
- Change and reason: Remove the history/callback/snapshot machinery and generic result records. Calculate the reference geometry explicitly, run three domains, crop final Yee fields, calculate relative norms at T, and render a large final-time comparison in plot_fields.py. No new helper module.
- Verification baseline: Saved old modules and current custom-source 12^3 PML/PEC, 5 ns history outputs under /private/tmp/capstone-final-time-comparison/. Their final absolute difference/reference norms provide an independent baseline for the changed final-time normalization. Captured source/solver/GIF hashes.
- Next: Implement, verify the final comparisons, run the current 50^3 setup and visually inspect the actual saved PNG/PDF.

## 2026-11-14T00:35:23-05:00 | final-time-comparison-complete

- Changed by: Codex, implementing Xiaodi's explicit final-time selection and request for concise code and readable plots.
- Recorded by: Codex.
- Context: Local main at dca455d; no commit, push or publication. Existing source/grid/solver/GIF edits preserved.
- Files: Rewrote src/fdtd/error_analysis.py and the error plotting section of src/fdtd/plot_fields.py; adapted src/tests/test_error_analysis.py; updated README.md, src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md. Generated ignored src/outputs/error_analysis.png, error_analysis.pdf and error_analysis.csv. The deleted helper remains absent; older history artifacts remain untouched.
- Change and reason: The 107-line analysis reads fdtd_3d constants directly, computes the sample/reference geometry and strict time limit, runs three solves, copies final native Yee samples and computes relative norms. One parameter remains: REFERENCE_PADDING=8. Removed history arrays, callback/snapshot machinery, generic records and configuration dictionaries. Errors now use the reference norm at T, rather than the peak norm over the time history. All plotting stays in plot_fields.py; the original fdtd plotting functions have identical ASTs to task-start backups.
- Verification: All seven tests passed in the sci environment after the final plot adjustment, including actual custom-current solves/export, strict boundary timing, matching Yee coordinates, signed relative errors, fixed-step CFL checks and second-order H time alignment. Independent 12^3 PML/PEC runs at 5 ns matched the earlier history's final raw difference/reference norms at relative tolerance 2e-14 after normalization conversion. Source, solver and existing fdtd GIF SHA-256 hashes match task-start values. Scoped git diff --check, Python AST parsing and local documentation links passed.
- Configured experiment: Current custom source, small 50^3 PML-8, reference 130^3 PEC and check 146^3 PEC; h=0.04 m, sample cube [-0.68,0.68]^3, reference half-widths 2.6 and 2.92 m, T=12 ns, 195 shared steps, dt=0.0615384615385 ns. Reference return bounds 14.243186865 and 16.3779970742 ns exceed T+0.0923076923077 ns. First-reference last safe step is 229. Total run/export time 45.944250416 s.
- Measured results: Relative final E error 7.978210341746784e-5; H error 0.7831477828834478. Reference/check changes E=6.428968497363356e-15 and H=2.8862405565568895e-11. The large final relative H discrepancy is retained as measured; its cause was not established by this task.
- Plot verification: Visually opened the final 3520x2420 PNG and rendered the one-page 1152x792-point PDF with pdftoppm. Both show legible axes/units, scientific color scales, aligned final Ez/Hz slices, signed differences and full 3D norm summaries. Corrected row spacing before the configured run. CSV agrees with the recorded final errors.
- Limitations: This is a centered-cube, compact-source, uniform-medium boundary/domain comparison. It does not detect common grid/source discretization error or prove exactly zero discrete reflection. Previous 90^3 history outputs are historical and use different source/grid settings and normalization.
- Next: Edit physics/grid/time in fdtd_3d.py and rerun error_analysis.py to refresh all three final-time outputs. The final relative H discrepancy is available for a separate numerical investigation.

## 2026-11-14T00:44:35-05:00 | remove-error-analysis-start

- Changed by: Codex, following Xiaodi's explicit instruction to delete all error-analysis files from this project.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; earlier local changes preserved. Remote fetch failed because github.com could not be resolved. No commit or publication requested.
- Files: Plan to delete src/fdtd/error_analysis.py, src/tests/test_error_analysis.py, analysis bytecode and src/outputs/error_analysis artifacts; remove the analysis-only function in src/fdtd/plot_fields.py and references in src/fdtd/fdtd_3d.py, README.md and src/README.md; update docs/PROJECT_STATUS.md and this timeline.
- Change and reason: Remove the analysis feature and generated results while preserving the FDTD solver, current settings and standard plotting. Existing timeline history remains as a record of earlier work.
- Next: Apply the requested deletion, inspect remaining files and verify the main modules still import.

## 2026-11-14T00:44:53-05:00 | remove-error-analysis-complete

- Changed by: Codex, at Xiaodi's explicit request to delete all error-analysis project files.
- Recorded by: Codex, working for Xiaodi Zhou.
- Context: Local main at dca455d; no commit, push or publication. Remote fetch was unavailable due to DNS.
- Deleted: src/fdtd/error_analysis.py; src/tests/test_error_analysis.py and its now-empty directory; src/fdtd/__pycache__/error_analysis.cpython-311.pyc; src/outputs/error_analysis.png, error_analysis.pdf and error_analysis.csv; src/outputs/error_analysis/field_comparison.png, field_comparison.gif, error_metadata.json, error_history.png and error_data.npz, followed by their empty directory. The old helper was already absent. Removed stale bytecode for modified fdtd_3d and plot_fields modules.
- Updated: Removed save_final_comparison from src/fdtd/plot_fields.py, analysis references in src/fdtd/fdtd_3d.py comments/docstring, and obsolete instructions from README.md and src/README.md. Updated docs/PROJECT_STATUS.md and appended this timeline. Previous timeline records are retained as history.
- Verification: fdtd_3d, yee_solver and plot_fields import successfully with the sci interpreter. Python syntax and README links pass. Searches find no analysis files or references in src or the READMEs. The source executable AST and retained plotting code are unchanged; solver and standard PNG/GIF hashes match task-start values. Scoped git diff --check passes. No new numerical experiment was needed for this removal.
- Limitations: This cleanup is confined to the selected project; external temporary verification folders and Git history were not altered.
- Next: The active FDTD folder contains fdtd_3d.py, yee_solver.py and plot_fields.py.

## 2026-11-14T00:47:49-05:00 | add-minimal-simulation-time

- Changed by: Codex, working for Xiaodi at the explicit request for a new err_analysis file containing only a time-returning function.
- Recorded by: Codex.
- Context: Local main at dca455d. Existing changes preserved; newly observed deletions of src/fdtd/fdtd_3d_H_pulse_current.gif and src/fdtd/fdtd_3d_current.gif were already present before this task, with unknown authorship. Remote fetch failed due to DNS. No publication requested.
- Files: Added src/fdtd/err_analysis.py; updated docs/PROJECT_STATUS.md, src/README.md and this timeline.
- Change and reason: One function simulation_time(a,b,B,c) returns ((B-a)+(B-b))/c in seconds. The docstring states centered geometry, source start at zero, uniform wave speed and the strict pre-reflection stopping requirement. This is the continuum arrival bound; timestep rounding is not included. No solver, plotting, simulation or extra helper added.
- Verification: Checked the explicit 1-second path-length example and the earlier reference geometry giving 14.243186864961096 ns; AST confirms exactly one function in the new file.
- Next: Await Xiaodi's next incremental instruction.

## 2026-11-14T01:00:08-05:00 | minimal-custom-pml-run-start

- Changed by: Codex, working for Xiaodi on the requested simple PML run returning E and H with fdtd_3d.custom_current.
- Recorded by: Codex.
- Context: Local main at dca455d; existing edits and GIF deletions preserved. Remote fetch failed due to DNS. The on-disk err_analysis timing function still lacks dt, while Xiaodi supplied the desired rounded version in chat; this task applies that supplied version with an accurate docstring.
- Files: Planned src/fdtd/err_analysis.py, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Change and reason: Add run_fdtd(T,dt) with explicit solver arguments, positive PML width, the custom current, fixed time-step count and final native E/H output. Existing solver already predicts the forward H half-step and averages to T, including PML.
- Next: Execute a PML custom-current run and check source selection, step size, output shapes and values; do not add plotting or helper modules.

## 2026-11-14T01:01:17-05:00 | minimal-custom-pml-run-complete

- Changed by: Codex, implementing Xiaodi's request for a simple PML run returning E and H with custom_current.
- Recorded by: Codex.
- Context: Local main at dca455d; no commit or publication. Remote fetch failed due to DNS; GitHub connector returned no open PRs. Existing source, solver, plot code, outputs and GIF deletions were preserved.
- Files: Updated src/fdtd/err_analysis.py, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Change and reason: Applied Xiaodi's supplied ceil-based safe-time function with a corrected docstring, then added run_fdtd(T,dt). The new function directly calls yee_solver.solve with fdtd_3d grid/PML values and fdtd_3d.custom_current, fixing the step count to retain dt. It returns electric/magnetic tuples already aligned to T by the existing PML-aware solver. No plotting, new helpers or test files added.
- Verification: Actual current 50^3, PML-8 custom-source run completed in 1.753 s, using 229 steps at T=14.0923076923 ns, dt=0.0615384615385 ns. The timing example used a=0.25, b=0.68, B=2.6 m and the current medium speed; T+1.5dt is below the reference arrival bound 14.243186865 ns. E shapes were (50,51,51), (51,50,51), (51,51,50); H shapes were (51,50,50), (50,51,50), (50,50,51). All components were finite and nonzero. Source callable identity, enabled PML metadata, time and dt were checked with USE_CUSTOM_CURRENT=False and USE_PML=False in memory, then restored. An 8^3 PML-2 zero-current run preserved E=H=0 exactly. Strict timing equality, invalid time/dt, noninteger step counts, unstable CFL and zero PML width checks passed. Syntax, exactly two functions, scoped whitespace and documentation links passed.
- Limitations: No reference-domain solve, error comparison or new numerical-accuracy claim. The caller supplies T and dt; simulation_time uses the stated continuum travel-time estimate and assumptions.
- Next: Use T=simulation_time(a,b,B,c,dt), then E,H=run_fdtd(T,dt). Continue only with Xiaodi's next requested increment.

## 2026-11-14T01:03:18-05:00 | restore-missing-pml-run-function

- Changed by: Codex, following Xiaodi's report that the file had not been updated.
- Recorded by: Codex, working for Xiaodi.
- Context: Inspected the exact project path and searched for duplicate analysis filenames. The sole src/fdtd/err_analysis.py contained Xiaodi's supplied timing function but no run_fdtd, unlike the earlier verified saved content. The intervening writer is unknown; no editor cause is assumed.
- Files: Updated src/fdtd/err_analysis.py and this timeline. Existing timing calculations and formatting were preserved; its stale docstring was corrected. No source, solver or plotting files changed.
- Change and reason: Added the requested run_fdtd(T,dt), using fdtd_3d grid/PML settings, explicit custom_current, fixed step count and final time-aligned E/H tuples.
- Verification: Read the saved file back, parsed both functions and executed a 50^3, PML-8 custom-current run at 12 ns with 195 steps. All six output arrays were finite and nonzero. SHA-256 before/after verification confirmed the saved file stayed unchanged during the check.
- Next: run_fdtd is present in the project file; no publication requested.

## 2026-11-14T01:09:37-05:00 | physical-domain-convention

- Changed by: Codex, recording Xiaodi's explicit request to remember the physical-domain definition for future larger-domain comparisons.
- Recorded by: Codex.
- Files: Updated docs/PROJECT_STATUS.md and this timeline; no computational code or output edits. Saved the requested convention as a separate Codex memory note.
- Decision: Physical domain means the interior inside the PML interfaces, excluding absorbing cells. Compare both runs on this same physical region with matching native Yee positions, spacing and time. The larger reference extends the computational domain without enlarging the comparison region.
- Observed changes: First read showed PML_CELLS=6 and NX=NY=NZ=50. A later source read showed NX=NY=NZ=100 with PML_CELLS=6. These edits were preserved; authorship is unknown. The final snapshot has h=0.02 m and physical half-width b=0.88 m for A=1 m. Stored definitions use b=A-p*h rather than a fixed numerical bound.
- Verification: Read current setup and solver physical_bounds calculation. An initial check assuming the first grid snapshot failed after the grid changed; a direct AST read verified the later 100^3 setting. No simulation was performed. run_fdtd still returns full-grid fields; comparison cropping is not implemented.
- Next: Use this convention for Xiaodi's next requested comparison step.

## 2026-11-14T01:13:22-05:00 | rename-pml-run-return-information

- Changed by: Codex, following Xiaodi's explicit request to rename run_fdtd to fdtd_with_pml and return physical-domain dimensions and information for later comparison.
- Recorded by: Codex.
- Context: Local main at dca455d. Existing source/solver/output edits and GIF deletions preserved; the output GIF size has changed since earlier inspections, with unknown authorship. Fetch failed due to DNS; no publication requested.
- Files: Updated src/fdtd/err_analysis.py, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Change and reason: Renamed the function without adding an alias. Return the existing solver result dictionary instead of only its E/H tuples, retaining physical_bounds, computational coordinates, spacing, cells, timing, material constants and PML settings. Add physical_lengths=physical_bounds[:,1]-physical_bounds[:,0], a three-component array [m] excluding PML. The simulation_time calculation and solver call are unchanged. No cropping or larger-domain comparison implemented.
- Verification: An actual custom-current 10x12x14 rectangular run with two PML cells per face returned physical bounds [-0.6,0.6] x [-1,1] x [-1.5,1.5] m and lengths [1.2,2,3] m, matching the inner PML interface nodes. Grid spacing [0.2,0.25,0.3] m, time 0.5 ns, dt 0.1 ns, five steps, native Yee shapes and finite nonzero E/H all checked. Both example selector flags were temporarily false during this check and restored. Read-back verified exactly simulation_time and fdtd_with_pml definitions; the saved-file hash stayed unchanged during validation.
- Next: Use result=fdtd_with_pml(T,dt), then read electric, magnetic and physical_lengths. Later comparisons must use the same physical region; fields currently cover the full computational grid.

## 2026-11-14T01:19:30-05:00 | fdtd-reference-start

- Changed by: Codex, working for Xiaodi on the requested larger-domain reference without PML.
- Recorded by: Codex.
- Context: Local main at dca455d; existing changes preserved. Current inspected fdtd_3d settings are 105^3, T_END_NS=10, PML_CELLS=10, CUSTOM_DIRECTION=(1,-0.5,1); these differ from earlier observations, with unknown authorship. No source edits planned. Remote fetch failed due to DNS.
- Files: Planned src/fdtd/err_analysis.py, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Change and reason: Add fdtd_reference(pml_result,B), using the completed PML run's grid, time and material data. Round requested reference half-width outward by whole cells to contain the original centered cube and align Yee samples. Disable PML explicitly, retain custom_current and the original physical comparison region, and reuse the safe-time condition.
- Next: Verify reference geometry, unchanged sampling/time/materials, no PML, safety validation and early-time field agreement on small real runs.

## 2026-11-14T01:20:43-05:00 | fdtd-reference-complete

- Changed by: Codex, implementing Xiaodi's requested larger-domain FDTD reference without PML.
- Recorded by: Codex.
- Context: Local main at dca455d; no commit or publication. Source/solver/plot code and generated outputs preserved.
- Files: Added fdtd_reference to src/fdtd/err_analysis.py; updated src/README.md, docs/PROJECT_STATUS.md and this timeline. No extra module or plotting added.
- Change and reason: fdtd_reference(pml_result,B) requires a centered cubic original grid and B>A, rounds the reference extent outward in whole original cells, and runs custom_current with pml_cells=0. It uses the PML result's final time, steps, CFL fraction and epsilon/mu; the common spacing and timestep are retained. simulation_time validates the reference return-time margin. physical_bounds and physical_lengths identify the unchanged original region of interest; padding_cells records the per-face enlargement. Full reference fields and existing solver metadata are returned.
- Verification: Real early-time custom-current PML/reference pairs on 20^3/24^3 and 21^3/25^3 grids, dt=0.05 ns and T=0.1 ns, verified containment, requested-B outward rounding, PML disabled, source callable identity, matching dt/time/steps/materials, and matching original node/cell-center coordinates within 1e-15 m. Requested B=1.17 m produced B=1.2 and B=1.19047619048 m, respectively. Relative E/H differences over the original physical region were 2.3824937276459202e-15/2.94101556307849e-15 and 1.7752001498541565e-15/2.3123584129683994e-15. Equal/smaller reference size, unsafe final time and noncubic original geometry were rejected before solving. Source settings patched for checks were restored. Saved-file hash/read-back, AST and documentation links checked.
- Limitations: No full-duration reference experiment or error plot generated. Reference walls remain PEC; the existing continuum safe-time estimate is a timing condition, not proof of exactly zero discrete boundary contamination. Custom-current settings must stay the same between runs.
- Next: Call pml_result=fdtd_with_pml(T,dt), then reference=fdtd_reference(pml_result,B). Physical-region extraction/comparison remains for the next requested step.

## 2026-11-14T12:21:53-05:00 | normalized-fdtd-start

- Changed by: Codex, working for Xiaodi on the explicitly authorized normalized-unit conversion and local Git commit.
- Recorded by: Codex.
- Context: Local main at dca455d; no staged changes. Remote fetch failed due to DNS. Local commit authorized; no push requested.
- Observed existing changes: README.md, src/README.md, docs/PROJECT_STATUS.md and this timeline contain prior workflow updates. src/fdtd/err_analysis.py is untracked and contains the three previously requested functions. src/fdtd/yee_solver.py includes fixed-step support and an edited SI permeability. src/fdtd/fdtd_3d.py currently uses 60^3 cells, T_END_NS=10, CFL=0.7, six PML cells, and a windowed sin(pi*t_ns) custom current; its old chirp parameters are unused. src/fdtd/plot_fields.py multiplies the displayed maximum by five. Authorship of intervening parameter/plot edits is unknown; preserve them except where normalization requires a change.
- Existing outputs: src/fdtd/fdtd_3d_H_pulse_current.gif and src/fdtd/fdtd_3d_current.gif are deleted, and src/outputs/fdtd_3d_current.gif is modified, all before this task. Preserve these states and leave generated artifacts outside the code commit.
- Planned files: src/fdtd/yee_solver.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py, src/fdtd/err_analysis.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Decision: Use a new normalized example with epsilon=mu=1, c=1/sqrt(mu*epsilon), T=10, custom-source duration 6, frequency 0.5 and amplitude 1. Remove ns/GHz conversions and SI plot labels; retain the Yee/PML algorithms, spacing and time-aligned output. This is not a rescaling chosen to reproduce the former SI experiment.
- Next: Implement the consistent units, verify numerical behavior and plots, and commit the source/documentation locally.

## 2026-11-14T12:25:29-05:00 | normalized-fdtd-verified

- Changed by: Codex, implementing Xiaodi's authorized normalized-unit conversion and local Git save.
- Recorded by: Codex; human owner Xiaodi.
- Context: Local main based on dca455d. GitHub connector returned no open PRs; shell fetch failed due to DNS. No push requested. The local code commit also saves the previously requested fixed-step solver support and three-function err_analysis.py workflow already present at task start.
- Files: Updated src/fdtd/yee_solver.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py, src/fdtd/err_analysis.py, README.md, src/README.md, docs/PROJECT_STATUS.md and this timeline. Generated ignored verification PNG/GIF under src/outputs/normalized_verification/. Preexisting tracked GIF edits/deletions listed in normalized-fdtd-start remain untouched and excluded from the commit.
- Change and reason: MU0=EPSILON0=1 and C0=1/sqrt(MU0*EPSILON0); solver CFL continues to use the actual epsilon and mu. Source/run settings now use normalized time directly, with T_END=10, CUSTOM_DURATION=6, CUSTOM_FREQUENCY=0.5 and CUSTOM_AMPLITUDE=1. Removed ns/GHz conversions, unused chirp parameters and SI labels. The custom source retains the existing windowed sine form and direction. Optional pulse/wire currents also use normalized time. PML strength is automatically recalculated from normalized impedance and thickness. The analysis wrapper explicitly passes the common material constants; reference c uses their square root. No changes to Yee/PML updates, output time centering, comparison geometry, or the existing factor-five plot scale. Updated unit documentation and removed references to the previously deleted API document.
- Numerical verification: Using the sci Python interpreter, 12^3, T=1, 40-step PEC/PML-2 runs were bitwise equal to the pre-edit solver when both were given normalized constants. Equivalent SI runs with scaled sources/units agreed in E/H/rho with relative errors [3.19e-16,4.82e-16,1.67e-16] for PEC and [4.58e-16,7.37e-16,1.67e-16] for PML. PML conductivity scaling and the PEC Gauss residual passed. A 10^3 zero-source run with epsilon=4, mu=9 used c=1/6 and two steps to T=0.7, with exactly zero E/H and the expected PML strength.
- Wrapper verification: PML/reference 20^3/24^3 runs at T=0.02, dt=0.01 retained identical physical bounds, material/time data and grid spacing; early physical-domain E/H relative differences were 2.36e-15/2.91e-15. PML/custom current stayed enabled in the wrapper with example selector flags false. Strict timing rounding and rejection of an unsafe reference passed.
- Full run and plots: The current 60^3, PML-6 physics setup reached T=10 in 743 steps, dt=0.0134589502, with finite E/H and physical bounds [-0.8,0.8]^3. Maximum physical-interior Gauss residual was 4.29e-15. A temporary in-memory frame stride of 20 produced a 1500x1200 PNG and a 39-frame 900x720 GIF; saved FRAME_EVERY remains 1. A separate 12^3 H run at T=1.5 exported both formats. Inspected E/H PNGs and an active-source GIF frame; normalized titles/axes are correct. The final E image is nearly dark because its field is weak relative to the preserved global color scale. Output rendering is not evidence of field accuracy.
- Other checks: All four modules parse; README/status links and git diff --check pass. Reviewed executable AST differences against task-start backups; solver update formulas are unchanged. No new helper modules, test suite or analysis plots were added.
- Limitations: This is a new normalized experiment, not the original SI experiment with the same physical parameters. No convergence study or full-duration large-reference comparison was performed. Standard prior output GIFs were not regenerated; verification artifacts are separate.
- Next: Save these eight source/documentation paths in the requested local commit; future physical-domain extraction/error comparison remains a separate user-directed step.

## 2026-11-14T12:52:49-05:00 | clearer-field-animation-start

- Changed by: Codex, working for Xiaodi on the request to make oscillations, changes and vector lengths visible in the GIFs.
- Recorded by: Codex; human owner Xiaodi.
- Context: Local main at 4f8a15d. No staged changes; remote fetch failed due to DNS, and the GitHub connector returned no open PRs. No push requested.
- Observed existing changes: src/fdtd/fdtd_3d.py now uses 50^3 cells, CUSTOM_AMPLITUDE=10 and phase=3*pi*CUSTOM_FREQUENCY*t; authorship is unknown. Preserve these source/solver settings. The two old GIF deletions under src/fdtd/ remain, and src/outputs/fdtd_3d_current.gif is modified (620 frames, 900x720). Existing outputs and plot_fields.py were backed up under /private/tmp/fdtd-visual-before-20261114 before replacement.
- Files planned: src/fdtd/plot_fields.py, src/README.md, docs/PROJECT_STATUS.md, this timeline, and regenerated src/outputs/fdtd_3d_current.png/.gif. Solver, source and analysis calculations will remain unchanged.
- Findings and plan: Magnitude slices hide sign reversals; the factor-five maximum and global arrow cutoff suppress visible motion. Use a selectable signed component (default z) on a fixed symmetric-log color scale, remove the inflated maximum, and rescale thicker arrows per frame with an explicit label and actual peak-amplitude readout. Keep the existing four-panel layout and avoid extra helper modules.
- Next: Verify signed/zero/weak fields and unchanged field data, regenerate the actual run, and inspect early, late and opposite-sign frames.

## 2026-11-14T13:02:48-05:00 | clearer-field-animation-complete

- Changed by: Codex, implementing Xiaodi's visualization request; recorded by Codex for Xiaodi.
- Context: Local main based on 4f8a15d. Local plotting/documentation save only; no push. Source amplitude changed independently from 10 to 100 while the task was active; authorship is unknown. That change was preserved and the final export reran the amplitude-100 source. The earlier 50^3 grid and phase=3*pi*CUSTOM_FREQUENCY*t edits were also preserved.
- Files: Updated src/fdtd/plot_fields.py, src/README.md, docs/PROJECT_STATUS.md and this timeline. Regenerated src/outputs/fdtd_3d_current.png and src/outputs/fdtd_3d_current.gif. No AI edit to src/fdtd/fdtd_3d.py, src/fdtd/yee_solver.py or src/fdtd/err_analysis.py. The existing deletions of src/fdtd/fdtd_3d_H_pulse_current.gif and src/fdtd/fdtd_3d_current.gif remain untouched. Generated artifacts and independent source changes are excluded from the local plotting commit.
- Change and reason: Removed the factor-five display maximum. SLICE_COMPONENT selects x/y/z (default z); slice data now retain sign, with red positive, blue negative and white zero. All frames share one symmetric-log color scale and readable fixed ticks, preserving amplitude interpretation while revealing weaker fields. Three-dimensional vectors use denser samples, thicker arrows and length=ARROW_LENGTH*min(box_lengths)*sqrt(|F|/sample_peak) in each frame; their directions are unchanged. Labels identify this scaling and report the actual max|F|. Plotting remains in one module with the existing four-panel output, and the solver's field calculations/time alignment are unchanged.
- Verification: Known native-Yee E/H fields checked positive/negative signed slices, exactly zero fields, sign reversal of arrow directions, weak-vector visibility, immutable input fields and fixed color normalization. A quarter-strength vector has half the drawn length, as required by the square-root display scale. Both E and H exported short verification PNG/GIF files successfully. Syntax, documentation links and git diff --check passed. Source/solver/analysis hash checks detected only the independently changed source amplitude; the final source snapshot stayed unchanged during its run.
- Actual regeneration: /Users/mark/miniconda3/envs/sci/bin/python ran the current 50^3, PML-6, amplitude-100 source through fdtd_3d.main(), T=10, CFL=0.7, 619 steps, dt=0.01615508885298869. All E/H components were finite. The output GIF has 620 frames at 900x720 (39,237,776 bytes); PNG is 1500x1200 (184,524 bytes). Final E component absolute maxima were [0.2393556919001619, 0.161234331473353, 0.23935569190016132]. Total final run/export time was 204.44 seconds. Environment: NumPy 2.4.3, Matplotlib 3.10.8, Pillow 12.1.1.
- Visual verification: Inspected the original GIF, representative previews, saved GIF frames at t=1.002 and 3.328 showing opposite signs, and the final PNG at T=10. Weak late fields and vector directions are visible; colorbar labels do not overlap. Interim renders were stopped after review to refine arrows/ticks and incorporate the changed source amplitude; temporary rendering preserved the prior complete output until successful replacement. Original output backups remain under /private/tmp/fdtd-visual-before-20261114.
- Limitations: Arrow lengths intentionally use a nonlinear, per-frame display scale; compare fixed color values and the max|F| readout for absolute amplitudes over time. This is visualization validation, not a new convergence or physical-accuracy study.
- Next: Open the standard updated GIF or rerun fdtd_3d.py. Adjust only SLICE_COMPONENT and ARROW_LENGTH in plot_fields.py for the chosen component and displayed arrow size.

## 2026-11-14T14:04:34-05:00 | dark-slice-style

- Changed/recorded by: Codex for Xiaodi's request for black backgrounds and shorter plot labels.
- Files: src/fdtd/plot_fields.py, src/README.md, docs/PROJECT_STATUS.md and this timeline. Blue/black/orange signed colors replace blue/white/red. Short titles remove the peak readout; fixed symlog color values still show amplitudes. Spatial axes use meters under the user's stated unit convention.
- Verification: Rendered PNG/GIF previews using previously verified cached 50^3, amplitude-10 fields; checked zero maps to black and visually inspected active.png. Python syntax and git diff checks passed. No physics calculation or standard output regeneration was performed. Preview files are in src/outputs/dark_preview/.
- Preserved: Independent fdtd_3d.py edits (100^3, PML-15, amplitude 1), existing tracked GIF modifications and two old GIF deletions. No solver/source edits, no push.

## 2026-11-18T17:45:45-05:00 | length-based-pml-paired-runs

- Owner: Xiaodi; actor/recorder: Codex. Base main 28d7e1a. User requests adapting analysis to their length-based PML and adding the next function to run both domains.
- Observed: fdtd_3d.py contains pml_length_to_cells and PML_length; current independent edits set 50^3 and length 0.3. Existing two src/fdtd GIF deletions and src/outputs/fdtd_3d_current.gif modification are preserved. No attribution inferred beyond the user's stated PML change. Remote fetch failed (github.com DNS); remote state not verified.
- Changed: src/fdtd/err_analysis.py recomputes PML cells from current length/settings. Added run_simulations(B, dt), which derives the actual physical interior, rounds reference bounds outward, computes the safe time window and runs both wrappers. Returns final fields and interval metadata; history sampling/error calculation remains next. Updated docs/PROJECT_STATUS.md and this timeline. Solver, source and plotting code unchanged.
- Verification: sci Python, in-memory 12^3/PML-length 0.2 settings, requested B=1.4, dt=0.05; reference 18^3 with actual B=1.5. Window [0.45,2.0], continuum return bound 2.083333333333333. Verified matching spacing/nodes/time, finite custom-current E/H, strict safety inequality, and length conversion despite a deliberately stale PML_CELLS value. Zero-current E/H remained exactly zero in both runs. git diff --check passed. No full configured run or new convergence claim. No push.

## 2026-11-18T17:50:46-05:00 | restore-paired-run-edit

- Codex for Xiaodi: current src/fdtd/err_analysis.py and supplied attachment had reverted to the old PML_CELLS wrapper and lacked run_simulations; cause/actor unknown. Restored the previously verified length conversion and paired-run function while preserving all newly added comparison comments. Reimported saved file and verified a 12^3/18^3 zero-source run, stale-cell override, equal dt and strict time margin. No other source files changed.

## 2026-11-18T17:52:16-05:00 | annotate-paired-run-geometry

- Codex for Xiaodi: annotated run_simulations in src/fdtd/err_analysis.py line by line in Chinese. Named actual pml_length explicitly and documented B > b + pml_length = A; retained direct B > A comparison to avoid floating-point reconstruction. Preserved other working changes. Checked rejection of B=0.9 and B=1.0 for A=1, and a zero-source 12^3/18^3 paired run with equal final time. No full simulation or plot changes.

## 2026-11-18T17:59:20-05:00 | standalone-analysis-entry

- Owner Xiaodi; actor/recorder Codex. Translated run_simulations annotations in src/fdtd/err_analysis.py to English and added main/__main__ so analysis runs without the ordinary simulation/export. Added REFERENCE_HALF_WIDTH=1.5 to src/fdtd/fdtd_3d.py alongside shared parameters. dt follows CFL; T_end follows the reference safety bound. Updated docs/PROJECT_STATUS.md and this timeline.
- Preserved independent source edits and existing GIF modifications/deletions. Observed an additional PML-length print in fdtd_3d during verification; authorship unknown, preserved.
- Verified actual __main__ via runpy with in-memory 12^3, PML length 0.2, requested B=1.4: reference 18^3, dt=0.0673575, observation [0.471503,1.95337], finite E/H, equal spacing/time and strict safety margin. Guards confirmed ordinary fdtd_3d.main and plot export were not called. git diff --check passed. Full configured simulation not run; histories/errors not yet implemented. No push.

## 2026-11-18T18:07:34-05:00 | final-comparison-png

- Codex for Xiaodi: added save_final_comparison to src/fdtd/plot_fields.py and called it from src/fdtd/err_analysis.py main. Saves src/outputs/pml_reference_final.png: matching native Ez xy slices inside the physical region, common linear signed black-centered colors, short labels. No spatial averaging, error calculation or GIF. Updated docs/PROJECT_STATUS.md and this timeline; unrelated work preserved.
- Verification: executed main with temporary in-memory 12^3/PML-length 0.2, B=1.4 settings, reference 18^3. Checked shared node/center coordinates and visually inspected the generated PNG at T=1.95337, z=0.0833. This is a small-grid preview, not a full configured run. git diff --check passed.

## 2026-11-18T18:11:25-05:00 | print-actual-analysis-geometry

- Codex for Xiaodi: added three print statements in src/fdtd/err_analysis.py main for actual PML thickness, reference half-width B and physical half-width b, read directly from solver result metadata. Syntax and git diff --check passed; no simulation rerun for this display-only change. Preserved unrelated edits.

## 2026-11-18T18:15:46-05:00 | relative-error-time-history

- Codex for Xiaodi: updated src/fdtd/err_analysis.py with optional solver callbacks, relative_l2_error, temporary physical-domain PML snapshots and per-step E/H relative errors during the observation window. Both simulations still start at zero. main saves numerical CSV and calls new save_error_history in src/fdtd/plot_fields.py, replacing the final raw-field plot call. Existing final-plot helper/output retained; unrelated source/GIF changes preserved. Updated docs/PROJECT_STATUS.md and this timeline.
- Checks: known 10-percent field scaling gives 0.1, identical fields give zero, zero reference norm gives NaN. On 12^3/18^3 custom-current runs, sampling endpoints/stride matched and final history errors matched an independent final-field crop/norm calculation. No spatial averaging. Final-time E/H alignment remains the solver's responsibility.
- Actual configured run: 50^3 PML / 76^3 reference, actual thickness 0.32, B=1.52, b=0.68, dt=0.0161658; 103 finite samples over [0.43647680350735707, 2.085389172312928]. Final E/H relative errors [7.645353395887044e-06, 4.085793767609731e-05]; peak E/H [1.7532811821045003e-05, 4.085793767609731e-05]. Saved src/outputs/pml_error_history.png/.csv; visually inspected the black-background two-curve plot. No claim of total discretization accuracy or validation against a still larger reference. No push.

## 2026-11-18T18:47:21-05:00 | peak-normalization

- Codex for Xiaodi: src/fdtd/err_analysis.py now collects absolute differences and reference norms, then normalizes by separate E/H maxima over sampled observation times. Added explicit formulas and norm definition in English comments. CSV retains absolute/reference histories. src/fdtd/plot_fields.py uses the new label, preserving independently selected blue/red colors. Updated docs/PROJECT_STATUS.md and this timeline; unrelated source changes preserved.
- Verified small 12^3/18^3 nonzero-source histories against fixed-peak division, known 10-percent scaling and zero-source undefined-relative behavior. Reused the previous full-size diagnostic norms in /private/tmp/pml_norm_diagnostic.npz to regenerate src/outputs/pml_error_history.png/.csv and visually checked the plot. No full FDTD rerun. Peak E/H 6.043785576024414e-6 / 6.523538677579468e-6.
- Scoped diff checks passed. Full diff check reports preexisting trailing whitespace in independently edited src/fdtd/fdtd_3d.py; left untouched. No push.

## 2026-11-18T19:18:56-05:00 | timing-progress-flops

- Owner Xiaodi; actor/recorder Codex. Added src/fdtd/run_metrics.py with print_progress, timed_call, estimate_fdtd_flops and timed_solve. Updated src/fdtd/yee_solver.py with optional step progress hook; fdtd_3d.py and err_analysis.py now use timed solves, and plot_fields.py exposes GIF rendering progress. Updated src/README.md, docs/PROJECT_STATUS.md and this timeline. User's current 100^3/source edits, color changes and tracked GIF edits/deletions preserved; no push.
- Metrics: wall time includes setup/source/callback work; analytic FLOP count includes core update/curl/charge and H alignment arithmetic only, with explicit conventions/exclusions. Reports ordinary solve/export separately, PML/reference separately and paired total. No hardware-throughput claim.
- Verification: 8^3 PEC and PML-2, T=0.1, 4 steps gave bitwise-identical E/H before/after instrumentation; progress sequence was 0..4. Hand-count 2^3 one-step estimates matched 706 PEC / 1984 PML operations (one output). Paired 12^3/18^3, 40-step run completed with per-run metrics. Actual two-frame PNG/GIF export to /private/tmp/fdtd_metrics_preview passed; observed solve+callbacks about 0.001 s and export 0.929 s for this tiny test only. Initial ordinary test used a stale in-memory PML_CELLS after reducing grid size and was rejected correctly; setting the test cell count consistently resolved it. No full configured benchmark.

## 2026-11-19T00:15:32-05:00 | three-step-safety-reserve

- Codex for Xiaodi: changed total safety reserve in src/fdtd/err_analysis.py from 1.5*dt to 3*dt, including the forward H half-step; updated corresponding comments/docstring. Verified strict bound and maximal permissible step for an exact-grid case and the B=5, h=0.025 case. No FDTD rerun or plot regeneration; prior outputs remain from the previous reserve. Three steps are a chosen margin, not proof of absent numerical boundary contamination.

## 2026-11-19T00:24:12-05:00 | pml-field-norm-columns

- Codex for Xiaodi: added pml_L2_E and pml_L2_H to run_simulations results and appended CSV columns in src/fdtd/err_analysis.py. They are unweighted native-Yee PML field norms inside the shared physical region, using the same definition as reference norms. Peak-normalized error formulas unchanged.
- Verified main with in-memory 12^3/18^3 settings; output redirected to /private/tmp/pml_norm_columns_check to preserve existing full-run artifacts. Checked final PML norms against independent final-array sums, all nine CSV columns and existing peak-error formula. No full run or replacement of user's outputs. Scoped diff check passed.

## 2026-11-19T22:34:28-05:00 | log-error-reference-norm-plot

- Actor/recorder: Codex for Xiaodi; branch main, base 28d7e1a. User requested an additional log-scale error/reference norm figure.
- Reconciliation: existing changes in docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/README.md, src/fdtd/err_analysis.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py, src/fdtd/yee_solver.py, untracked src/fdtd/run_metrics.py, deleted src/fdtd/fdtd_3d_H_pulse_current.gif and src/fdtd/fdtd_3d_current.gif, and modified src/outputs/fdtd_3d_current.gif were preserved. Current analysis safety is 50*dt (user-described edit); other intervening authorship is not inferred.
- Changed src/fdtd/plot_fields.py: added save_error_norms with separate E/H log panels, error and reference norms, dark background, and gaps for zero/nonfinite values. Labels explicitly describe unweighted discrete L2 norms.
- Changed src/fdtd/err_analysis.py: main calls this function, reports its path and includes its time in plot_seconds. Existing error plot/CSV formulas unchanged. Updated docs/PROJECT_STATUS.md and this timeline.
- Verification: parsed both Python files; rendered src/outputs/pml_error_norms.png from the existing 356-row CSV (t=0.17512958165418652..4.957514311441587), and visually checked labels, curves and log axes. No FDTD rerun; no scientific validation of the existing CSV implied. Plot-module diff whitespace check passed.
- Limitations: git fetch failed because github.com could not resolve. No commit or push; next ordinary analysis run generates both figures automatically.

## 2026-11-20T00:03:58-05:00 | spherical-field-extraction

- Actor/recorder: Codex for Xiaodi; main at 28d7e1a. User authorized clean English-commented field extraction and plotting. Existing dirty paths recorded in the preceding entry remain preserved; no attribution of additional intervening edits is inferred.
- Added src/fdtd/field_extraction.py: sphere_points uses CUSTOM_CENTER/RADIUS, validates strict source enclosure and physical containment, generates latitude rings plus one sample per pole. trilinear samples each native Yee component without cell-center averaging or extrapolation; extract_sphere returns Cartesian E/H and geometry at the solver result time. main previews geometry only.
- Updated src/fdtd/plot_fields.py with save_sphere_samples; generated src/outputs/sphere_samples.png with 514 points, R=0.1875 and physical half-width 0.275 from current settings. English comments describe non-equal-area samples and single-snapshot scope. Updated docs/PROJECT_STATUS.md and this log.
- Verified all six staggered coordinate layouts reproduce a multilinear analytic field within 5e-15; unique points, poles, sphere radius, invalid radius rejection and extrapolation rejection passed. Extracted finite (514,3) E/H from an actual 12^3, two-step custom-current PML solve. Generated and visually inspected the configured geometry figure; scoped whitespace check passed. No full configured solve or time-history recording.
- Limitations: snapshot extraction requires unchanged source metadata; surface quadrature weights and history storage are not implemented. Remote access remains unavailable from prior DNS failure; no commit or push.

## 2026-11-20T01:26:51-05:00 | spatial-material-functions-custom-source

- Actor/recorder Codex for Xiaodi, main base 28d7e1a. User explicitly requested material functions in fdtd_3d and only custom_current. Preserved current grid, source formula/parameters, PML settings and unrelated plot/GIF edits. Removed alternative source definitions/settings as authorized.
- Files: src/fdtd/fdtd_3d.py, src/fdtd/yee_solver.py, src/fdtd/err_analysis.py, new src/tests/test_material_functions.py, src/README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md.
- epsilon/mu callables sampled once on native E/H grids; local division in both PEC/PML updates and H alignment. Positive-real validation, homogeneous PML checks, conservative CFL from material minima, material-array metadata. Default functions return 1. Existing scalar solve calls remain valid. Corrected the custom-current formula comment to match the unchanged implemented waveform.
- Analysis consumes the new material functions and rejects nonuniform material timing instead of using vacuum constants. Its existing 50*dt safety parameter was not changed. Whitespace cleaned in the two edited entry points.
- Verification: four unittest cases pass (six-grid material sampling, local E update/H alignment, div(epsilon E)=rho and div(mu H)=0, zero-loss PML equivalence, uniform scalar/callable equivalence, invalid material/PML/CFL rejection). Compared uniform PEC/PML solutions against pre-edit solver saved temporarily; agreement within 1e-14 relative/1e-15 absolute, new scalar versus callable bitwise equal.
- Integration: 12^3 ordinary PNG/GIF export to /private/tmp/material_function_check; 152-step uniform 12^3/36^3 analysis pair; 20-step heterogeneous nonzero-loss PML finite; sphere extraction compatible; nonuniform analysis guard verified. Scoped diff whitespace checks pass. No configured 90^3 rerun, no claim of dielectric-interface convergence.
- Remote still inaccessible from earlier DNS failure. No commit or push. Next: define/test an actual dielectric geometry if requested.

## 2026-11-20T01:50:22-05:00 | both-fields-single-solve

- Actor/recorder Codex for Xiaodi; branch main, base 28d7e1a. User requested E and H plots together. Preserved current material/source/grid settings and unrelated changes.
- Changed src/fdtd/fdtd_3d.py to record both fields in one solve and export separately; main returns paths keyed by E/H. Changed src/fdtd/plot_fields.py to use distinct fdtd_3d_E and fdtd_3d_H PNG/GIF names. Updated status and this timeline.
- Verified an in-memory 12^3, two-step uniform PML run in /private/tmp/fdtd_both_fields: four distinct readable artifacts, both GIFs three frames. Scoped whitespace check passed. No configured large simulation, no removal of previous outputs, no commit or push.

## 2026-11-20T03:18:14-05:00 | dielectric-bunny-example

- Actor/recorder Codex for Xiaodi; main base 28d7e1a. Added requested separate bunny entry point. Observed existing 90^3, T_END=2, PML length .4, sphere epsilon6 settings and deleted old output GIF; authorship of intervening edits unspecified, preserved all. Other dirty paths remain as previously logged.
- Added src/fdtd/fdtd_3d_complex_geometric.py, src/fdtd/assets/bunny.off and assets/README.md. Closed libigl tutorial mesh, native E-grid containment masks, epsilon4/mu1, source outside bunny, one-cell homogeneous collar. Reuses shared setup without mutating it or changing solver.
- Added save_dielectric_geometry to src/fdtd/plot_fields.py; generated src/outputs/bunny/bunny_geometry.png and visually checked. Updated src/README.md, docs/PROJECT_STATUS.md and this timeline. E/H exports are separate in bunny output directory.
- Installed trimesh5.2.1 and rtree1.4.1 in sci after sandbox networking failed; approved escalated download/install succeeded. Git fetch failed DNS; no commit/push.
- Validation: downloaded mesh has 3485 vertices/6966 faces, watertight positive volume. Known-box inside/outside epsilon check passed. In-memory 40^3, PML8, T=.15, source radius .08 test completed eight steps with finite nonzero E/H, both epsilon values and four readable PNG/GIF artifacts in /private/tmp/bunny_fdtd_check. PML placement rejection passed. Four existing material unittests passed. Scoped whitespace check passed.
- No full90^3 solve, interface convergence or scattering accuracy claim. The preview is a smooth mesh; numerical material remains staircase sampled.

## 2026-11-20T03:31:22-05:00 | bunny-field-overlays

- Codex for Xiaodi; main base 28d7e1a. User requested clearer bunny shape in E/H plots. Observed BUNNY_EPSILON now 2 (intervening authorship unspecified); preserved this and other settings.
- src/fdtd/plot_fields.py: optional slice_center sampling with recorded exact coordinates; translucent mesh in vector panel, gold true mesh-plane intersections in slices, physical-region limits for bunny, brighter bunny vectors and dark export style. src/fdtd/fdtd_3d_complex_geometric.py passes bunny-centered slices and mesh metadata for rendering only. Solver unchanged. Updated docs/PROJECT_STATUS.md and this timeline.
- Verified 40^3, PML8, T=.8, 40-step small run; four readable outputs, five frames per GIF in /private/tmp/bunny_overlay_check. Visually inspected E PNG. Constant-field and default/custom slice-coordinate checks passed; scoped diff check passed. Initial section-path method required unavailable networkx; replaced with direct mesh-plane segments, no added dependency.
- Full configured run and existing outputs not regenerated. Mesh outline is continuous input geometry, not the exact staircase material boundary. No commit/push.

## 2026-11-20T10:59:38-05:00 | publish-src-authorized

- Actor/recorder Codex for Xiaodi; main base 28d7e1a. User explicitly requested pushing src files to GitHub. Remote fetch succeeded with network permission; origin/main equals local base, no unpublished prior commits.
- Publishing current src/README.md, src/fdtd/err_analysis.py, fdtd_3d.py, plot_fields.py, yee_solver.py, field_extraction.py, run_metrics.py, fdtd_3d_complex_geometric.py, assets/README.md, assets/bunny.off and src/tests/test_material_functions.py, plus existing deletions of src/fdtd/fdtd_3d_H_pulse_current.gif, src/fdtd/fdtd_3d_current.gif and src/outputs/fdtd_3d_current.gif. Include accumulated docs/PROJECT_STATUS.md and docs/TIMELINE.md per project recording rules. Ignored generated outputs remain local.
- Observed current grid120^3, T_END1.5, reference half-width1.5, bunny epsilon2; preserved intervening edits without assigning authorship. All four material unittests pass, Python syntax parse passes, diff whitespace check passes. Prior smoke/plot checks remain documented above; no full current run. Analysis still homogeneous-only, safety50dt (older three-step docstring is stale).
- Source/mesh publication authorized by this request. No history rewriting or force push.

- Publication validation clarification: staged full-tree whitespace check flagged trailing spaces in the unchanged upstream bunny.off asset. Python/Markdown whitespace checks pass; retained the asset byte-for-byte to preserve its recorded SHA-256. Commit 09af488 contains the authorized source changes.

## 2026-11-21T12:51:53-05:00 | interactive-electric-magnitude

- Codex for Xiaodi; base364f842. User requested |E|-only normal-box visualization. Preserved existing edits in fdtd_3d.py and err_analysis.py (current80^3,T3,sphere radius.3/epsilon6).
- Added src/fdtd/fdtd_3d_magnitude.py; shared simulation settings, only magnitude HTML output, ~60 time samples and max32 display points/axis. Added sample_e_magnitude/save_e_magnitude in src/fdtd/plot_fields.py. Common-center component averaging before norm, fixed log1p rendering with actual-value ticks, box/physical outlines, time slider/play/pause/orbit. Installed Plotly7.1.0 in sci. Updated src/README.md, docs/PROJECT_STATUS.md and this log.
- Actual80^3 run completed297steps toT3; reran after visual adjustment. Output src/outputs/fdtd_3d_E_magnitude.html embeds Plotly for offline viewing. Browser verified volume rendering, rotation and time selection; playback also exercised. Constant(3,4,0) Yee-field magnitude test gives5 and correct subsampling dimensions; scoped whitespace check passes.
- Display downsampling is not solver coarsening; values below.01percent of sampled global peak are hidden, not zero. Existing sphere material retained, no bunny. No commit/push.

## 2026-11-22T16:33:00-05:00 | nonuniform-error-analysis

- Actor/recorder Codex for Xiaodi, base364f842. User authorized nonuniform epsilon/mu comparison, no bunny changes. Preserved current fdtd_3d.py edits (observed50cells/axis at import) and analysis50dt reserve; other existing visualization/document edits remain intact.
- Changed src/fdtd/err_analysis.py: replaced uniform_materials with componentwise material_speed_bound, validates homogeneous exterior, optional known WAVE_SPEED_BOUND, common auto CFL on both domains, conservative arrival lower bounds, reference overlap material check. Existing callbacks, native-field norms, output columns and plotting unchanged. Corrected stale three-step comments to actual50steps.
- Added src/tests/test_nonuniform_analysis.py; updated src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Verification: six tests pass, including12^3/36^3 epsilon4/mu2 and epsilon.25/mu.5 sphere pairs, common spacing/time, strict reserve, independent final error sums, matching material arrays and nonuniform-exterior rejection. Known speed bound sqrt8 and override4 checks pass. Uniform outputs agree with pre-edit snapshot to1e-12relative/1e-14absolute. Small nonuniform main generates two readable PNGs and finite19x9 CSV in /private/tmp/nonuniform_analysis_check. Scoped diff checks pass.
- No full saved-parameter run; sampled minima require resolved extrema or an external analytical upper bound. Continuum bounds do not guarantee zero numerical precursor contamination. No commit or push.

## 2026-11-22T23:18:08-05:00 | theory-guide-start-reconciliation

- Actor/recorder: Codex for Xiaodi; branch main, base 364f842. User requested an English theory guide in the project folder.
- Existing dirty files: docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/README.md, src/fdtd/err_analysis.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py and untracked src/tests/test_nonuniform_analysis.py. Earlier entries describe analysis/visualization work; intervening authorship is not inferred. Current fdtd_3d.py has 90 cells/axis, T_END=1.5, CUSTOM_DIRECTION=(1,-1,1), SPHERE_RADIUS=.3, SPHERE_EPSILON=6 and epsilon default=True. Preserved all source changes.
- Read current rules, records, extraction and H-alignment code. Marked the documentation task in docs/PROJECT_STATUS.md. Source-file checksums recorded temporarily to detect accidental edits.
- Remote refresh failed because github.com could not resolve; no pull or publication attempted. Local documentation work can proceed.

## 2026-11-22T23:23:23-05:00 | english-theory-guide-and-pdf

- Changed/recorded by Codex for Xiaodi; main, base 364f842. User requested a local English theory guide and then a PDF version.
- Added local docs/THEORY_GUIDE.md and docs/THEORY_GUIDE.pdf; updated docs/PROJECT_STATUS.md and this timeline. Guide covers continuous Maxwell equations, Love equivalent currents, retarded/frequency Green functions, vector/scalar potentials, explicit finite-distance E/H kernels, native Yee interpolation and time alignment, weighted sphere integration, delayed sampling, running DFT versus FFT costs, validation and a Schneider Chapter 14 reading map.
- Inspected actual field_extraction.py and magnetic_at_e_time contracts. Clearly identifies snapshot-only extraction, missing surface weights/history/reconstruction, one-way scope and homogeneous-exterior requirements. References checked primary sources; no new-method or measured-performance claim.
- Validation: local links and display-math delimiters passed; 16x32 ring patch weights at radius .325 sum to 4*pi*r^2; Ns=514/Nt=1024/Nw=513 arithmetic checked. Temporary analytic check used epsilon=mu=c=1, dipole p(t)=(1,-.4,.7)*sin(pi*t/4)^4 for 0<t<4 and zero outside, sphere radius .5, observers (1.2,.2,.3) at t=3.1 and (2,-.7,.3) at t=4.2. Integrating exact traces/derivatives with Gauss-Legendre latitude and uniform longitude gave relative E/H errors below 6e-15 at 32x64 points, with refinement from 8x16 and 16x32. This checks the continuous kernels and quadrature, not FDTD extraction or sampled-time accuracy.
- PDF built from the Markdown through temporary LaTeX, compiled twice without overflow or missing-glyph warnings. All nine pages rendered and visually inspected, including equation signs, tables, references and appendix pagination. PDF text checks passed. All nine project Python files retain their pre-task hashes; full working-tree diff whitespace check passed. No solver run or code implementation was performed.
- Limits: new guide files are ignored by the existing publication allowlist and remain local; no ignore-rule changes, staging, commit or push. Existing dirty source/test files and earlier log/status edits remain preserved. Next: user review of the guide; implementation requires a separate request.

## 2026-11-24T15:38:11-05:00 | current-fft-start

- Actor/recorder: Codex for Xiaodi; branch main, base 364f842. User requested freq.py to inspect the current's temporal FFT; plotting remains in plot_fields.py.
- Existing changes preserved: docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/README.md, src/fdtd/err_analysis.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py and untracked src/tests/test_nonuniform_analysis.py. Current source uses 90 cells/axis, T_END=1.5, duration=1, frequency=.5 and direction=(1,-1,1). Analysis safety now reads 15*dt, with stale 10/50-step comments; this unrelated change is observed, not edited or attributed.
- Read project rules/records, actual source, solver source-sampling convention, plotting code and local diffs; saved temporary pre-task copies. git fetch failed because github.com could not resolve; the GitHub connector returned no open PRs. No pull, staging, commit or publication.
- Plan: evaluate the signed three-component current at its center without running FDTD; use an independently editable FFT sample interval, finite-record transform normalization and a dark PNG. Validation will use known signals and the current configured source.

## 2026-11-24T15:40:11-05:00 | current-fft-implemented

- Actor/recorder: Codex for Xiaodi; main, base 364f842. Added src/fdtd/freq.py; added save_current_spectrum to src/fdtd/plot_fields.py; updated src/README.md, docs/PROJECT_STATUS.md and this timeline. Generated src/outputs/current_spectrum.png.
- The entry point evaluates the existing custom_current at its center, component by component, without an FDTD solve. Independent DT=.001, END_TIME=None (uses fdtd_3d.T_END), F_MAX=10 (plot only). Returned spectrum is the nonnegative-frequency finite-record transform dt*rfft(J), with eightfold zero padding, retained DC, no extra window or absolute-value rectification. Comments distinguish frequency-grid spacing from record resolution and frequencies from Hz/GHz. Plot uses six black-background panels for the three signed histories and FFT magnitudes.
- Verification: AST parsing and git diff --check passed. Temporary known-signal checks verified complex sine/cosine coefficients, negative DC, arbitrary-bin direct DFT equality, one-sided Parseval weighting, zero input and invalid settings. The current configured sine-product pulse was independently integrated analytically; max absolute Fourier error on 0<=f<=10 decreased from 6.49e-9 to 3.81e-10 to 5.98e-13 or smaller as dt decreased from .01 to .005 to .001. No tests or parameter changes were written into the source setup.
- Ran the actual freq.py entry point: 1500 samples over a record of 1.5, Nyquist=500, FFT-grid peak near 1.08333 cycles/time unit for all three components. Opened and visually checked current_spectrum.png. Temporary pre-task copies confirm fdtd_3d.py, yee_solver.py, err_analysis.py and field_extraction.py are unchanged.
- Limitations: this is the prescribed current at one spatial point, not a spectrum of the propagated E/H fields or a measurement of the solver timestep. The finite source envelope broadens/shifts spectral peaks relative to CUSTOM_FREQUENCY. Resolution and aliasing remain controlled by record duration and DT. Remote fetch unavailable as recorded above; no staging, commit or push.

## 2026-11-24T17:23:19-05:00 | direct-retarded-integration-start

- Actor/recorder: Codex for Xiaodi; main, base 364f842. User requested a simple latitude/longitude, spacetime-Green-function implementation in near-to-far-field.py, with an explanation and numerical checks.
- Reconciled and preserved preexisting edits in docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/README.md, src/fdtd/err_analysis.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py, and untracked src/fdtd/freq.py and src/tests/test_nonuniform_analysis.py. Current saved grid is now 150 cells/axis (previous record: 90); T_END=1.5, uniform material defaults, source radius .05, PML length .4. Intervening authorship is unknown. Analysis safety/comment discrepancies remain unrelated and untouched.
- Read repository instructions/records, current native extraction, callback/time-alignment contracts and the local theory guide's explicit E/H kernels. Saved temporary pre-task copies. git fetch failed because github.com could not resolve; the GitHub connector returned no open PRs. No staged changes or publication.
- Updated docs/PROJECT_STATUS.md with the authorized local task. Plan: full surface histories with area weights, causal delayed sampling and explicit Maxwell kernels; PNG plotting in plot_fields.py; analytic dipole convergence and a small actual FDTD check. Current 150^3 production settings will not be reduced on disk.

## 2026-11-24T17:31:29-05:00 | direct-retarded-integration-implemented

- Actor/recorder: Codex for Xiaodi; main, base 364f842. Added src/fdtd/near-to-far-field.py and src/tests/test_near_to_far_field.py. Added only save_exterior_fields to src/fdtd/plot_fields.py; updated src/README.md, docs/PROJECT_STATUS.md and this timeline. Existing fdtd_3d.py, yee_solver.py, err_analysis.py and field_extraction.py match saved pre-task bytes; all preexisting plotting code is preserved.
- Implementation: reuse native Yee trilinear interpolation and already time-aligned H. Record every solver step, retaining sphere histories rather than full-volume histories. Latitude patch weights sum to 4*pi*R^2; extra north/south samples have zero integration weight. Use Js=n cross H, Ms=-n cross E and normal-trace equivalent charges in the full retarded E/H kernels. Time derivatives use second-order differences, delayed values use linear interpolation; zero prehistory and explicit rejection of unrecorded future data. Homogeneous exterior/collar checks precede the solve. No Fourier transform, spherical modes, unknown-current equation or two-way boundary coupling.
- Verification: eight unittest cases passed in 6.082 s with /Users/mark/miniconda3/envs/sci/bin/python. Analytic dipole at (.07,-.04,.03), p(t)=(1,-.4,.7)*sin(pi*t/4)^4 on 0<t<4, sphere R=.5, observers (1.2,.2,.3) at 3.1 and (2,-.7,.3) at 4.2, epsilon=mu=1: largest relative E/H error .0182369/.00443707/.00112565 for 8x16/16x32/32x64 at dt=.005. At 32x64, temporal refinement dt=.08/.04/.02 reduced maximum error .0111518/.00352044/.00167740. Nonunit epsilon=2.25, mu=4 check passed with appropriately scaled pulse/time.
- Independent FDTD comparison: same custom-current formula with source radius .12 in memory only, [-1,1]^3, T=1.4, CFL=.7, PML thickness .25, sphere R=.45 with 24x48 quadrature and probe (.62,.11,.07). Relative time-L2 E/H trace errors were (.0335697,.0453143) for 24^3 and (.0108018,.00986297) for 48^3. Tests also check areas/poles, causal zero output, invalid observation locations, missing future history, heterogeneous enclosure and actual callback recording independent of visualization stride.
- Actual configured entry point completed: 150^3, source radius .05, duration 1, frequency .5, direction (1,-1,1), epsilon=mu=1, PML length .4 and target 1e-10, T_END=1.5, 279 steps, dt=.005376344086021506. Recorded 280x514x3 arrays per field on R=.325 and reconstructed point (2,0,0) for t=[1.675,3.175]. Observed inclusive solver+callback time 147.580 s and integral .062 s; estimated core arithmetic 160,084,969,560 operations is not a hardware measurement.
- Generated local src/outputs/near_to_far_field/surface_history.npz (6,943,054 bytes), exterior_fields.npz, near_to_far_field.png and sphere_samples.png. All numeric arrays finite, weight sum agrees with sphere area, both PNGs opened and visually checked. Changed component line styles so overlapping Hy/Hz remain identifiable, then regenerated the field PNG from saved data without rerunning FDTD. Reloaded NPZ with allow_pickle=False and reproduced exterior arrays exactly. AST parsing and working-tree whitespace checks passed.
- Limits: this is a known-data exterior representation; numerical PML/extraction/time/quadrature errors remain. Material checks are sampled and cannot establish homogeneous continuation beyond the computational box. These tests do not certify a global error bound for the configured 150^3 run. Matplotlib used a writable temporary cache after sandbox cache warnings; both image exports completed. Remote fetch restriction remains as recorded at start; no staging, commit or push. Next: user review of the direct baseline and optional angular/time refinement using its reusable histories.

## 2026-11-24T17:32:45-05:00 | concurrent-parameter-edits-observed

- Recorded by Codex for Xiaodi; main, base 364f842. Final byte-preservation audit detected external edits made after the successful pre-export comparison. Authorship is unknown and is not inferred from timestamps.
- Observed src/fdtd/fdtd_3d.py: NX/NY/NZ changed from 150 to 180. Observed src/fdtd/err_analysis.py: safety changed from 15*dt to 20*dt. Codex did not make either edit and preserved both. Solver, sphere extraction and preexisting plotting functions still match pre-task copies. New/edited task Python files parse successfully; working-tree whitespace check passed.
- Clarification to direct-retarded-integration-implemented: reported full-run measurements and saved arrays belong to the completed 150^3 configuration (also stored in surface_history.npz), not the now-saved 180^3 configuration. The next near-to-far-field.py invocation reads the new settings; no 180^3 run has been performed. Updated docs/PROJECT_STATUS.md accordingly and informed the user. No additional numerical work or publication is needed for these unrelated parameter edits.

## 2026-11-25T13:03:49-05:00 | near-to-far-publication-start

- Actor/recorder: Codex for Xiaodi; main, base 364f842. User explicitly requested GitHub publication of the new near-to-far-field work; no additional approval is needed for this scoped upload.
- Read rules, current records, branch, recent commits, staged/unstaged changes and all nonignored untracked paths. GitHub connector confirms main still at 364f842 and no open PRs. Sandboxed git fetch failed DNS; approved network access refreshed origin successfully. No pull into the dirty tree.
- Reconciliation: current local grid is now 50^3 with CFL=.9; err_analysis safety remains 20*dt. The new script observer changed to (2,5,10). Intervening authorship is unknown. Preserve all current settings; include the current observer in the authorized new script.
- Preparing only src/fdtd/near-to-far-field.py, src/tests/test_near_to_far_field.py, save_exterior_fields in src/fdtd/plot_fields.py, the corresponding src/README.md section, docs/PROJECT_STATUS.md and docs/TIMELINE.md. Existing local changes to source settings, err_analysis, freq.py, test_nonuniform_analysis.py, other plotting functions and unrelated document sections remain unpublished. Outputs remain local.
- Built an isolated candidate from the current remote-equivalent base to test exactly what will be shared. Existing checked-in dependencies are reused. No files have been published at this point.

## 2026-11-25T13:04:48-05:00 | near-to-far-publication-validated

- Actor/recorder: Codex for Xiaodi; main, base 364f842. The user-authorized publication is limited to src/fdtd/near-to-far-field.py, src/tests/test_near_to_far_field.py, the save_exterior_fields addition in src/fdtd/plot_fields.py, the near-to-far section of src/README.md, docs/PROJECT_STATUS.md and docs/TIMELINE.md. The current script observer (2,5,10) is retained.
- Verification on an isolated tree built from the remote-equivalent base and only these selected changes: all eight near-to-far unittests passed in 3.674 s. Relative direct-FDTD time-L2 E/H errors decreased from (.0373800,.0529839) at 24^3 to (.0123637,.0110114) at 48^3 with existing checked-in source defaults. Analytic angular/time convergence, area, causality and material checks also passed. Existing 120^3/default-material geometry preflight passed; no new full-size simulation. Python parsing and selected-diff review passed.
- The published plotting change adds exactly one 32-line function; other local plot edits, current-spectrum/nonuniform-analysis work, source settings, assets and generated outputs are excluded. Local source hashes match the publication-start snapshot. Status and timeline distinguish past local results from this published source tree.
- Ready for the authorized commit and fast-forward push. Verify the GitHub main head and changed-file list after publication; no force push or history rewriting.

## 2026-11-25T13:05:51-05:00 | near-to-far-publication-confirmed

- Actor/recorder: Codex for Xiaodi. Committed and pushed 0fcf6f19f963283282891cffb29ce0da5f1bdc9b (Add direct time-domain near-to-far field reconstruction) to origin/main with a normal fast-forward from 364f842.
- GitHub connector independently confirms main at this SHA and exactly six changed paths: docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/README.md, src/fdtd/near-to-far-field.py, src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py. The staged contents exactly matched the tested isolated tree; staged whitespace checks passed.
- Post-push source hashes match the publication-start snapshot and the index is clean. Existing unrelated working-tree changes remain preserved/uncommitted. Generated outputs were not published. This confirmation and the local status note are not an additional code change or commit. No further publication action is required for the requested feature.

## 2026-11-26T17:32:30-05:00 | remove-redundant-sphere-poles-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. The user's annotations explicitly request removing the two zero-weight pole samples and explaining the radius, surface weights, native interpolation, component indices, per-point delays and generic Green-function input.
- Read rules, current records, sampler/integrator/plot/tests, local diffs and recent commits. Existing modified docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/README.md, src/fdtd/err_analysis.py, src/fdtd/fdtd_3d.py, src/fdtd/plot_fields.py and untracked src/fdtd/freq.py and src/tests/test_nonuniform_analysis.py are preserved. Their scope matches earlier records; intervening authorship is not inferred.
- Sandboxed git fetch failed DNS; GitHub connector independently confirms main at 0fcf6f1 and no open PRs. No pull, staging, commit or push. Current saved source settings are 50^3, CFL=.9, source radius .05, actual PML thickness .4 and physical bounds [-.6,.6]^3; the automatic sampling radius is (.05+.6)/2=.325.
- Saved pre-task file copies/hashes and an analytic-dipole surface/reconstruction in /private/tmp/sphere_no_poles_xvlgbl5d. Planned source scope: src/fdtd/field_extraction.py, src/fdtd/near-to-far-field.py, src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py and src/README.md, plus project status/timeline. Validate exact agreement with the previous weighted reconstruction, existing convergence/FDTD checks and a refreshed geometry-only preview. Retain existing saved field histories.

## 2026-11-26T17:34:09-05:00 | sphere-poles-removed-and-settings-observed

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Removed the two additional points from src/fdtd/field_extraction.py, removed their appended weights in src/fdtd/near-to-far-field.py, and removed pole-specific slicing/markers from src/fdtd/plot_fields.py. Updated src/tests/test_near_to_far_field.py and src/README.md for ring-only shapes. Added the area-element explanation dS=(R*dtheta)*(R*sin(theta)*dphi) beside the integrated patch weights. Retained the zero-weight skip for compatibility with old saved histories.
- Observed concurrent external saved changes: src/fdtd/fdtd_3d.py grid 50^3 -> 60^3 and src/fdtd/near-to-far-field.py sampling 16x32 -> 8x128. Authorship is unknown; Codex preserved them. Current source radius .05 and actual physical half-width .6 still give sphere radius .325. The new entry-point sample count is now 1024; 16x32 helper defaults give 512.
- Initial tests: seven of eight passed. The direct-FDTD convergence-ratio assertion failed with inherited editable CFL=.9. Running the exact pre-task test/source snapshot reproduced the same failure and errors: E/H (.02214962,.04180305) at 24^3 and (.01364403,.00622177) at 48^3. This predates the pole removal. Fixed only the benchmark setup to its previously validated CFL=.7; the production CFL=.9 is unchanged. Full rerun pending.
- Before/after analytic comparison: all retained sample coordinates, weights and histories match exactly; reconstructed E/H are bit-for-bit identical. Old 514-point histories still reconstruct identically. File-preservation checks detected the two external changes above; they are not overwritten or attributed to Codex. No production FDTD rerun, old-output replacement, commit or push.

## 2026-11-26T22:36:23Z | sphere-poles-removal-verified

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Completed src/fdtd/field_extraction.py, src/fdtd/near-to-far-field.py, src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py and src/README.md; updated docs/PROJECT_STATUS.md and this timeline. The sampler now returns only latitude-ring points; area weights still cover the full sphere. Interpolation, per-point retarded times and field kernels are unchanged.
- Validation: all eight near-to-far unittests passed in 4.992 s. Analytic spatial/time refinement errors match the previous baseline. With the benchmark's explicit CFL=.7, direct-FDTD relative time-L2 E/H errors decrease from (.03356972,.04531434) at 24^3 to (.01080180,.00986297) at 48^3. At fixed 16x32 sampling, retained coordinates/weights/history values and reconstructed E/H match the pre-task 514-point baseline bit-for-bit; legacy histories remain compatible. Scoped AST comparisons confirm unrelated functions are unchanged; solver, analysis, spectrum and nonuniform-test hashes are unchanged. The production source has only the separately observed external 50-to-60 grid edit.
- Rendered and visually inspected /private/tmp/sphere_no_poles_xvlgbl5d/preview/sphere_samples.png: radius .325, no pole markers/legend, 64 samples. That preview uses an intervening externally saved 8x8 configuration. Subsequent inspection observed N_THETA=8 and N_PHI=2 in src/fdtd/near-to-far-field.py; the existing validation requires N_PHI>=3. These angular edits (128 -> 8 -> 2 longitudes) are preserved without attributing authorship. The preview is explicitly not a new field-simulation result.
- Verification metadata and pre-task copies remain under /private/tmp/sphere_no_poles_xvlgbl5d. git diff --check passed. Generated production histories/plots, unrelated source changes and the empty index are preserved. No commit/push or full configured simulation. Handoff explains all seven annotations and the existing minimum longitude count.
- Final saved-parameter read after the checks showed N_THETA=8 and N_PHI=3, which satisfies the existing minimum. This further external edit is preserved. Sample counts always follow N_THETA*N_PHI; the inspected temporary preview remains explicitly the earlier 8x8 geometry.


## 2026-11-26T19:07:07-05:00 | retarded-point-validation-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. User approved an error test at (0.45,0.10,0.05) after discussion of the retarded electric/magnetic representation. Plan: record direct native-interpolated E/H at this point during the same sphere FDTD run, reconstruct at identical solver times, save vector errors and a dark four-panel diagnostic in plot_fields.py. This is a reconstruction consistency check against numerical FDTD, not an exact-field error bound.
- Inspected rules, records, source, tests, staged/unstaged state and remote. Sandboxed git fetch failed DNS; GitHub connector confirms main at 0fcf6f1 and no open PRs. Preserve all existing dirty/untracked files and the empty index. Planned edits: src/fdtd/near-to-far-field.py, src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Reconciled intervening saved changes (authorship unknown): fdtd_3d.py now uses 80^3, CFL=.95 and cosine carrier inside custom_current; its older sine comment is stale. near-to-far-field.py now has 64x128 angular points. Keep these settings and the source unchanged. Current T_END=1.5, physical half-width .6, R=.325. Existing err_analysis.py, freq.py, field_extraction.py, test_nonuniform_analysis.py and earlier documentation/plot changes remain outside this task.
- Saved pre-task copies and hashes in /private/tmp/ntf_point_validation_xido9o1z. Baseline tests were run before edits. Next: implement, verify relevant checks, run the actual saved configuration and inspect generated output. No publication requested.


## 2026-11-26T19:08:39-05:00 | retarded-point-validation-implemented

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Added optional validation_point recording to src/fdtd/near-to-far-field.py in the same callback/solve, checked sphere/physical-box containment, and added validate_reconstruction with three-component norm equations and explicit zero-reference handling. main now saves reconstruction_validation.npz and calls the new save_reconstruction_error in src/fdtd/plot_fields.py. src/README.md documents outputs and the numerical-reference limitation.
- Updated src/tests/test_near_to_far_field.py to verify in-run probe data exactly equal an independent probe-only solve, assert one solve for recording, and check same-time metrics, zero denominators and invalid point locations. The pre-edit baseline passed all eight tests in 4.795 s with the current cosine source; its 24/48-grid relative time-L2 E/H errors were (.05546005,.08271383) -> (.01734252,.01649531). Fresh ten-test verification launched.
- Preservation checks: source/settings/solver/analysis/sampler/spectrum/nonuniform tests match pre-task hashes. Existing Maxwell kernels and plotting functions match their pre-task ASTs. git diff --check passed. Next: run the full saved 80^3, 64x128 configuration, inspect the new error plot and report measured results. No GitHub write.


## 2026-11-26T19:10:07-05:00 | retarded-point-validation-verified

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Completed src/fdtd/near-to-far-field.py, src/fdtd/plot_fields.py, src/tests/test_near_to_far_field.py, src/README.md, docs/PROJECT_STATUS.md and this timeline. One run records sphere and direct probe data; reconstruction uses the same physical times. All ten near-to-far tests passed in 4.913 s. Direct-FDTD benchmark errors match the pre-task baseline exactly; analytic angular/time refinement is unchanged. Independent probe-only runs match the new recorded probe arrays exactly, and tests assert the recording routine calls the solver once.
- Actual saved configuration run: cells=(80,80,80), CFL=.95, epsilon=mu=1, current cosine waveform unchanged, source radius .05, R=.325, 64x128=8192 sphere samples, validation point (.45,.10,.05), dt=.013636363636363636, 110 updates and 111 records over [0,1.5]. FDTD/callback wall time 6.889 s; far observer (2,5,10) integral .756 s; validation integral .763 s. E/H relative time-L2 errors .012258032030900555/.005986575048246921; maximum peak-normalized errors .015510543071506086/.009591756654907562. Final instantaneous E/H ratios .03343123214286992/.16957322251241572.
- Generated src/outputs/near_to_far_field/reconstruction_validation.npz and reconstruction_error.png; refreshed surface_history.npz, exterior_fields.npz, near_to_far_field.png and sphere_samples.png through the ordinary entry point. Verified saved times exactly match, E/H are (111,3), references equal recorded probes, and norms/ratios recompute correctly. Visually inspected the diagnostic. Tiny numerical early tails initially expanded log axes below 1e-39; adjusted display only to eight decades below the largest norm (log_decades=None restores all positives), regenerated the plot from saved data and inspected it again. No underlying values are clipped or replaced.
- Preservation: final hashes confirm fdtd_3d.py, field_extraction.py, yee_solver.py, err_analysis.py, freq.py and test_nonuniform_analysis.py are unchanged from this task's start. Existing reconstruction kernels and plotting functions match pre-task ASTs. Existing dirty/untracked work is preserved; no staging, commit or publication. Verification metadata and pre-task copies are in /private/tmp/ntf_point_validation_xido9o1z.
- Limitation/handoff: the reference is direct numerical FDTD, not an analytical truth; shared discretization errors may cancel. Aggregate errors do not bound each instantaneous ratio (final H is about 17%). Current source only spans two cells in radius; this run alone is not a mesh-convergence claim. Re-running near-to-far-field.py regenerates the validation with saved fdtd_3d parameters.


## 2026-11-26T19:33:34-05:00 | editable-near-field-grid-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. User asks to put an editable grid count at the top of near-to-far-field.py after the temporary 120^3 experiment. Plan: add GRID_N=120, apply it in main, recalculate PML cells from the existing physical PML_length, and keep bounds/source/materials/duration inherited from fdtd_3d.py. Files: src/fdtd/near-to-far-field.py, src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Inspected current files, rules, diffs and status; remote connector confirms main still 0fcf6f1 and no open PRs. All existing dirty/untracked work is preserved. Observed later saved parameters (authorship unknown): fdtd_3d.py now 100^3, T_END=2 and target reflection 1e-12; near-to-far-field.py uses 256x256 angular samples. These edits will be preserved. Pre-task snapshots: /private/tmp/ntf_grid_parameter_s8obua3f.
- Reconciliation of prior read-only diagnosis: five in-memory experiments recorded in /private/tmp/ntf_error_diagnosis_20261126.json, with no project edits/output overwrites. Same [-1,1]^3 box: 80^3 with 32x64, 64x128, 128x256 quadrature gave relative time-L2 E/H (.01260866,.00589397), (.01225803,.00598658), (.01223221,.00595249). Halving dt alone at 80^3 gave (.00939374,.01044153); 120^3 at the same CFL=.95 gave (.00583999,.00320359). These were not enlarged-domain tests or saved full-field runs.
- Next: implement the single override, verify main passes the intended grid/PML settings and run relevant existing checks. No publication requested.


## 2026-11-26T19:34:31-05:00 | editable-near-field-grid-verified

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Added GRID_N=120 at src/fdtd/near-to-far-field.py:27 with clear per-axis/None comments. main overrides only cells and recomputes PML cells from PML_length; None uses the inherited grid. Updated src/README.md and docs/PROJECT_STATUS.md with the behavior and maintained this timeline. No new helper abstraction, solver/kernel change or grid-domain enlargement.
- Verification: captured actual main-to-record_surface arguments: GRID_N=120 gives (120,120,120) and 24 PML cells; None gives the inherited (100,100,100) and 20 PML cells. Bounds/current identity preserved; invalid counts 0,-1,12.5 reject before solving. A complete temporary main run with in-memory GRID_N=40, angular sampling 8x16 and T_END=.8 passed, saving artifacts only to /private/tmp/ntf_grid_parameter_check_c555jfct. Saved cells/spacing/physical bounds were (40,40,40)/.05/[-.6,.6]^3 and both validation metrics were finite. Patches restore production settings after checks.
- Final review: only near-to-far-field.py, src/README.md and project records differ from this task's snapshot /private/tmp/ntf_grid_parameter_s8obua3f. AST checks confirm every source function except main is unchanged. git diff --check passed. Existing production outputs and all unrelated saved edits were preserved; no full 120^3/256x256 production rerun, staging, commit or publication. User can now edit line 27 and run the file directly.


## 2026-11-26T20:05:44-05:00 | analytic-dipole-check-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. User requested a separate file to check the proposed analytic-dipole reconstruction error. New src/fdtd/analytic_dipole_check.py will prescribe a compact smooth dipole moment, evaluate exact E/H on a sphere and at (.45,.10,.05), call the existing retarded integrator, and save errors and signed-field comparisons. This is a separate ideal-point-dipole benchmark, not an exact solution for custom_current; no FDTD solve or PML boundary is used. Plot functions remain in src/fdtd/plot_fields.py.
- Inspected rules, records, actual source/tests, status/diffs and remote via connector (main 0fcf6f1, no open PRs). Preserved pre-existing dirty/untracked files. The saved near-to-far GRID_N is now 160 (external edit, authorship unknown), with 256x256 angular samples; these parameters and fdtd_3d settings will not be altered. Pre-task snapshot: /private/tmp/analytic_dipole_check_rymhli42.
- Planned scope: new analytic checker and focused tests, plotting labels/new comparison plot, src/README.md and project records. Check moment derivatives, Maxwell curl equations away from the source, causality and angular/time convergence, then run the configured analytic-only entry point and inspect its figures. No publication requested.


## 2026-11-26T20:11:05-05:00 | analytic-dipole-check-complete

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Added src/fdtd/analytic_dipole_check.py and src/tests/test_analytic_dipole_check.py. The standalone benchmark uses exact point-dipole sphere fields and the existing reconstruct_fields kernel, then compares against the exact observer field at identical times. It prescribes p(t), not custom_current, and performs no FDTD/PML solve. Top-level settings include moment, duration, homogeneous material, sphere, observer and angular/time sampling. Retained near/induction/radiation terms; documented equations, shapes, support and error denominators. A complete record also includes late surface-contribution cancellation errors.
- Updated src/fdtd/plot_fields.py only to add save_dipole_comparison and optional reference_label (default FDTD) to save_reconstruction_error. Updated src/README.md and docs/PROJECT_STATUS.md; maintained docs/TIMELINE.md. New outputs are local ignored files under src/outputs/analytic_dipole/: dipole_fields.png, reconstruction_error.png and analytic_dipole_validation.npz. Existing FDTD/reconstruction outputs were not replaced.
- Verification: eight new tests passed in 2.196 s; ten existing near-to-far tests passed in 4.747 s. Moment derivatives agree with independent finite differences; nonunit-medium Maxwell curl residuals were 1.37125e-8 and 1.37281e-8. Mock checks assert no solver/source evaluation during the benchmark. Geometry, causality, zero-reference NaNs and invalid configurations pass. Angular refinement at dt=.0025 gives E/H relative time-L2 ratios [(.0156927165,.0184096678),(.00396332691,.00442129690),(.000921104367,.00105339174)] for 8/16/32 rings with twice as many longitudes. Time refinement at 32x64 points gives [(.0415202727,.0406081387),(.0109703583,.0108763834),(.00316064718,.00324090313)] for dt=.04/.02/.01.
- Executed configured main: epsilon=mu=1, P0=(1,-1,1), pulse duration1, R=.325, observer(.45,.10,.05), 32x64 points, dt=.005, T_END=2.5, 501 records. E/H time-L2 ratios .00127611926776/.00141063696864; maximum peak-normalized ratios .00112348819757/.00122342550838. NPZ fields/shapes/metrics independently checked, both PNGs visually inspected. This measures integral/time-sampling error for an ideal analytic dipole, not full-pipeline accuracy for the finite-volume current.
- Scope review: source/solver/extraction/analysis/current/frequency files and existing test files byte-match /private/tmp/analytic_dipole_check_rymhli42. Preserved user's GRID_N=160 and near-to-far 256x256 sampling. git diff --check passed. No staging, commit, publication or memory update. Handoff: run analytic_dipole_check.py; edit its top constants for independent benchmarks.


## 2026-11-26T20:25:22-05:00 | fdtd-dipole-validation-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. User clarified the essential validation is FDTD surface E/H -> existing integral -> exact analytic fields, including solver accuracy. New src/fdtd/fdtd_dipole_check.py will run the actual Yee solver with a volume-normalized discrete point-dipole current, compare surface and direct-probe fields to the same analytic dipole, and reconstruct the probe from recorded FDTD surface histories. Plotting stays in plot_fields.py. Plan measured grid refinement and fixed-spacing expanded-domain checks to distinguish boundary sensitivity. This is a benchmark, not a universal proof of solver accuracy.
- Read project rules and current source/records, inspected dirty tree and empty index. Existing analytic_dipole_check N_THETA/N_PHI are now 128/128 (external saved edit; authorship unknown); preserve. Other pre-existing work, normal FDTD/custom_current and near-to-far settings remain. Snapshot: /private/tmp/fdtd_dipole_check_fesflq43. Shell git fetch failed DNS; trying connector read-only remote inspection. No publishing requested.
- Planned edits: new FDTD benchmark and focused tests, optional parameter arguments for reusable exact dipole formulas, plotting, src/README.md and these project records. Verification pending.


## 2026-11-26T20:32:25-05:00 | fdtd-dipole-validation-complete

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Added src/fdtd/fdtd_dipole_check.py and src/tests/test_fdtd_dipole_check.py. New entry point runs ONE actual Yee solve, records FDTD sphere/probe E/H on native-component interpolation stencils at aligned times, reconstructs the probe using the existing kernel, and compares all stages with exact dipole fields. All benchmark parameters, including GRID_N, are editable at the top. Analytic fields never populate solver state or replace numerical surface samples. It is an ideal-point-dipole benchmark, not the finite-volume custom_current problem.
- Source mathematics: J_alpha^(n+1/2)=delta_h,alpha * [p_alpha(t_(n+1))-p_alpha(t_n)]/dt. Tent weights at each native E grid satisfy sum(delta_h)*h^3=1 and preserve CENTER; time sums telescope to the prescribed moment and zero final polarization. Finite-grid source support is an approximation that shrinks under refinement. Positive homogeneous material constants, source/stencil/sphere/PML clearance and full observation-window checks are explicit. Existing solver/CFL/time alignment retained.
- Also changed src/fdtd/analytic_dipole_check.py only to permit optional moment/material/position/duration arguments in its exact formulas; defaults and user's 128x128 angular settings preserved. src/fdtd/plot_fields.py adds save_fdtd_dipole_error and optional direct-probe overlay in save_dipole_comparison. Updated src/README.md, docs/PROJECT_STATUS.md and this docs/TIMELINE.md. The normal FDTD/current/solver/extraction/error-analysis/near-to-far files and existing tests remain byte-identical to /private/tmp/fdtd_dipole_check_fesflq43. Remote connector verified main 0fcf6f1 with no open PRs after shell fetch failed DNS.
- Executed default main: grid80^3 in [-1,1]^3, h=.025, dt=.010080645161290322, 248 steps/T=2.5, CFL=.7, epsilon=mu=1, P0=(1,-1,1), pulse duration1, R=.325, observer(.45,.10,.05), 32x64 sphere samples, PML .4/order3/target1e-10. Time-L2 E/H ratios: sphere .00870896888205/.00808502487510; direct probe .01327113422259/.01387643531140; reconstruction .01150081202899/.01152342555832. Solve+callbacks14.040s. Saved and visually inspected all three PNGs in src/outputs/fdtd_dipole/ and independently verified NPZ shapes/times/norm metrics. These ratios are not instantaneous relative errors.
- Validation: 13 analytic/new FDTD tests passed in13.330s, 10 existing reconstruction tests in6.086s. After tightening the source-free interpolation collar to two cell diagonals, the focused zero-source/invalid-geometry test passed in.154s. Checks include source moment/centroid on shifted native grids, exact temporal polarization, no reference-field injection (deliberately corrupting reference leaves FDTD fields unchanged), zero-reference NaNs, geometric guards, original analytic Maxwell/casuality/refinement and existing FDTD integration tests.
- Fixed 16x32 sphere samples, refinement grid24/40/64: surface E/H ratios (.1015475893,.0904639161),(.0340537988,.0324451514),(.0136198563,.0125509039); probe (.1351269158,.1583031204),(.0519538827,.0532096131),(.0199294439,.0214551745); reconstruction (.1243598592,.1242904642),(.0435396158,.0445434940),(.0177371537,.0184476734). All decrease with refinement. Summaries in src/outputs/fdtd_dipole/grid_refinement.json.
- Boundary sensitivity: expanded the default80^3/A=1 run to120^3/A=1.5 with identical h=.025, dt, step count248, sphere/point/source and PML thickness .4. Expanded solve+callbacks53.827s. E/H time-L2 field changes normalized by exact reference: probe5.56481907737e-6/5.33307464603e-6; reconstruction5.31793078205e-8/5.73547431986e-8. Also a40^3/A1 vs60^3/A1.5 check at h=.05,dt/steps fixed: probe1.76298080051e-4/1.19705070386e-4; reconstruction6.07406225620e-6/9.89324471844e-6. Saved default sensitivity in src/outputs/fdtd_dipole/boundary_check.json; expanded arrays/logs remain under /private/tmp. These are sensitivity measurements, not a rigorous boundary-error bound.
- Scientific scope: validation covers this homogeneous, lossless dipole experiment and finite observation window. Total errors include source deposition, FDTD dispersion/time stepping, interpolation, PML and reconstruction quadrature/time operations. No claims about arbitrary heterogeneous/dispersive problems or exact late weak-field relative accuracy. No staging, commit, publication or memory update. Handoff: run fdtd_dipole_check.py and change GRID_N to test resolution; normal source settings remain untouched.
## 2026-11-26T21:15:00-05:00 | project-progress-draft-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. The user requested an English first-draft PDF summarizing the project from its beginning. Scope: a project report, editable source and document-generation script; preserve all solver, example, test and numerical-output files. No simulation, commit or publication is requested.
- Read the shared rules, proposal, theory guide, lecture-note verification section, project history and actual source. Inspected the dirty tree and empty index. Shell fetch failed DNS; GitHub connector independently confirms main 0fcf6f1 with no open PRs. Existing source/doc edits and untracked files are preserved.
- Reconciliation: the current fdtd_dipole_check.py has GRID_N=120 and 256x256 angular samples; its saved NPZ agrees. Authorship of these later saved changes is unknown. Current saved reconstructed time-L2 E/H errors are .005168189858363905/.005194543630867802. The analytic-only saved run uses128x128 points. These supersede the default80/32x64 output snapshot for reporting the latest run, not the historical entries. err_analysis.py executes safety=20*dt while comments mention10/50; document this discrepancy without changing code.
- Planned artifacts: docs/PROJECT_PROGRESS_DRAFT.md, matching PDF and a compact evidence manifest, document figures, src/scripts/build_project_progress_pdf.py, status and timeline updates. Recompute reported metrics from saved arrays, render and inspect every PDF page, verify source files remain unchanged. Prior tests are historical evidence, not newly executed tests.

## 2026-11-26T21:24:11-05:00 | project-progress-draft-complete

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Delivered a 13-page English working draft in docs/PROJECT_PROGRESS_DRAFT.pdf, editable source docs/PROJECT_PROGRESS_DRAFT.md, evidence manifest docs/PROJECT_PROGRESS_DRAFT_DATA.json and builder src/scripts/build_project_progress_pdf.py. Updated docs/PROJECT_STATUS.md and this timeline. The draft covers the project goal, continuous and discrete Maxwell equations, PML/reference tests, variable media and optional bunny, native Yee interpolation, retarded exterior evaluation, analytic verification, measured errors, limitations and next experiments.
- Figures retained in docs/project_progress_figures/: sphere_sampling.png is a newly rendered geometry-only 16x32 illustration; fdtd_dipole_error.png and dipole_fields.png are copies of the existing latest saved benchmark figures. No production solve was run. Recomputed the latest saved 120^3/256x256 metrics directly from arrays: reconstructed E/H relative time-L2 ratios .005168189858363905/.005194543630867802 and maximum peak-normalized ratios .00714674928133886/.006342291223155999. Earlier fixed-surface refinement and fixed-spacing boundary checks are explicitly separate experiments. Tests cited in the report are historical outcomes, not newly executed tests.
- Verification: all 13 PDF pages rendered at 110 dpi and individually visually inspected; formula/figure/table layout checked. PDF text has the expected key numerical values and stays within page margins. Builder AST, evidence code/figure SHA-256 hashes and git diff --check pass. Existing source/test files match the pre-task baseline; only the two project record files changed among pre-existing snapshot files. A mixed-runtime PDF dependency import was resolved by running document QA with the bundled Python runtime; no package installation or project dependency changes.
- Final PDF: 1,178,722 bytes, SHA-256 9e3d1669033358c635b669227bc3acef400fd1276392fb91372e664d17d99edc. No solver edits, new numerical simulations, test-suite rerun, staging, commit, publication or memory update. This is a reference draft, not a submission-ready final report; remaining experiments and the err_analysis safety-comment discrepancy are identified without altering code.

## 2026-11-26T21:26:19-05:00 | project-progress-latex-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. User approved the English summary and requested LaTeX. Scope is format conversion of docs/PROJECT_PROGRESS_DRAFT.md into an editable docs/PROJECT_PROGRESS_DRAFT.tex, native-math PDF and a portable source/figure ZIP; preserve the report's claims, equations, numerical results and source figures. No solver edits or new numerical experiments.
- Read shared rules, current report/status/timeline and Git state. Existing dirty source/tests remain untouched; no additional unlogged source changes were identified against the immediately preceding report task. Pre-task hashes and the original PDF are backed up at /private/tmp/project_progress_latex_gcn0_qln. Native pdfLaTeX and required core packages are available. Remote inspection is read-only; no staging, commit or publication is requested.
- Plan: compile and inspect every rendered page, check tables/equations/references and source packaging, then update docs/PROJECT_STATUS.md and this timeline.

## 2026-11-26T21:31:18-05:00 | project-progress-latex-complete

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Added docs/PROJECT_PROGRESS_DRAFT.tex and docs/PROJECT_PROGRESS_LATEX_README.md; rebuilt docs/PROJECT_PROGRESS_DRAFT.pdf with native LaTeX math and packaged docs/PROJECT_PROGRESS_LATEX.zip. Updated docs/PROJECT_STATUS.md and this timeline. The English content, numerical results, 27 displayed equations, six tables and three existing figure assets are preserved; inline notation, equation numbering and typesetting were improved. No new project code was required.
- Portability: ZIP contains PROJECT_PROGRESS_DRAFT.tex, PROJECT_PROGRESS_LATEX_README.md and project_progress_figures/dipole_fields.png, fdtd_dipole_error.png, sphere_sampling.png. Independently extracted to /private/tmp/latex_portable_check_8ziiqwkq and compiled twice using pdfLaTeX, with no Python/BibTeX/simulation dependency. The .tex source is now the report editing entry point; the Markdown snapshot and earlier ReportLab builder are retained unchanged.
- Verification: final PDF has 13 pages, individually rendered and visually checked. After typography/figure-size adjustments, only pages 2,3,5,9 changed; each was re-inspected and the other page renders were byte-identical. All 27 displayed equations match the Markdown source verbatim. The independently built PDF has the same extracted page text as the reviewed copy. Key reported numerical values, page margins and all source/figure hashes checked; only three raster images exist in the PDF (the figures), so equations are native text/vector output. No overfull boxes, undefined references or compile errors; harmless underfull spacing notices remain around tables.
- Scope: pre-existing numerical sources/tests, Markdown report, evidence manifest and figure files match the pre-task baseline at /private/tmp/project_progress_latex_gcn0_qln. No new simulation, test-suite rerun, staging, commit, publication or memory update. Shell git fetch remained blocked by DNS; connector PR inspection returned no open PRs. Final PDF is 883,340 bytes; SHA-256 be91026856f4df179cc28ea7efd7d3556461b900dfda61cd2880d33cee33a5d4. Next: edit the .tex file or upload the source ZIP to Overleaf.

## 2026-11-26T22:11:01-05:00 | spherical-dipole-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. The user requests a separate file following the analytic dipole validation workflow, replacing direct surface integration with spherical-harmonic exterior reconstruction. Implement a low-order, causal time-domain baseline, with editable parameters and existing dark plots. Preserve the Yee solver and direct-integral baseline.
- Inspected shared instructions, current sources/tests, documentation, Git status/diffs and recent commits. Existing dirty files are preserved; later authorship is not inferred. The source/test hash snapshot is /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/spherical_dipole_before_ctuwg79i/hashes.json. Shell fetch again failed DNS; no pull, staging or publication.
- Plan: add src/fdtd/spherical_dipole_check.py and numerical verification under src/tests/; give the shared dipole plotting function an optional method label. Project status, src/README.md and this timeline will describe actual verification. Radial electric/magnetic traces determine outgoing TE/TM modes in a homogeneous, source-free exterior with zero initial fields and no monopole charge. A causal rational radial transfer derived from the modified spherical Bessel polynomial replaces the original point-by-point retarded surface sum; no FFT.
- Verify against the existing exact dipole, including displaced sources, nonunit media, both polarizations, pole directions, angular/time refinement and truncation order. Full FDTD coupling and high-order conditioning are outside this first benchmark; neither accuracy nor speedup is claimed before measurement.

## 2026-11-26T22:17:04-05:00 | spherical-dipole-complete

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Added src/fdtd/spherical_dipole_check.py and src/tests/test_spherical_dipole_check.py. Updated src/fdtd/plot_fields.py only to accept an optional dipole-curve method_label and explain it; default remains Integral. Updated src/README.md, docs/PROJECT_STATUS.md and this timeline. The new file has editable settings and commented projection/radial-transfer equations; it reuses the exact dipole and plotting functions, not the Green-function summation.
- Mathematics: project n.E and n.H onto real spherical harmonics with dOmega=dS/R^2. Propagate each mode through the outgoing modified-spherical-Bessel rational transfer, integrated with scipy.signal.lsim in dimensionless ODE time c*t/R, then apply (r-R)/c delay. Maxwell curl equations restore tangential E/H with the material factors and signs. All finite-distance terms are retained. The propagation functions contain no source/reference evaluation. Checked primary sources include DLMF 10.49.1/10.49.12, Klinkenbusch 2011 (10.1029/2011RS004670), and SciPy lsim/sph_harm_y documentation. Local SciPy is 1.17.1.
- Actual default run: sphere R=.325, source centered with P0=(1,-1,1), duration1, epsilon=mu=1, point(.45,.10,.05), L_MAX1, 32x64 angular samples, dt=.005, 501 sphere records on [0,2.5]. Observer interval [.13868092477478522,2.638680924774785]. E/H time-L2 ratios .0007229818798963905/.0007497355067637515; peak-normalized maxima .0007284292974638683/.0007116211740123115. Calculation .236 s excluding plotting. Files in src/outputs/spherical_dipole/: dipole_fields.png, reconstruction_error.png, spherical_dipole_validation.npz. Both figures visually inspected; errors independently recomputed from saved arrays. Matplotlib cache warnings from the first run were resolved using writable temporary MPLCONFIGDIR/XDG_CACHE_HOME, without changing the project environment.
- Convergence experiments: at l=1 and dt=.00125, latitude counts8/16/32 (twice as many longitudes) produce E errors .0101178402/.00245357697/.000607179921 and H .0106276555/.00257731071/.000637864658. At 48x96 points, dt=.02/.01/.005 gives E .00733514961/.00183846403/.000509139543 and H .00740989916/.00185773840/.000519284210. With source offset(.08,-.04,.02), 32x64 points, dt=.0025, L=1/2/3/4/6 gives E .404825014/.0920849109/.0220312180/.00517065526/.000941173379 and H .453203190/.0974743635/.00845999972/.00225657965/.000950760757. These are time-L2 ratios for stated experiments, not general error bounds.
- Verification: six new unittest cases passed in2.463s; the subsequently extended zero-reference/coverage case passed in.038s. Eight existing analytic-integral tests passed in1.933s. Tests independently use Gauss-Legendre quadrature to isolate temporal error, exact electric fields and their magnetic dual, nonunit epsilon/mu, translated coordinates, polar and distant observers, angular refinement, displaced sources and truncation convergence. AST parsing and git diff --check pass. Baseline hashes confirm every pre-existing numerical/test file is unchanged except plot_fields.py, whose exact three edits were isolated and verified against its original hash.
- Limits and handoff: this is an analytic-surface benchmark, not a new FDTD validation or replacement of PML. The code accepts the existing sphere-history dictionary, but no FDTD-fed run was performed. Outgoing homogeneous zero-initial-field/zero-net-charge assumptions and low-order scope are explicit; large-L conditioning is not addressed. Centered differentiation can smear a discrete wavefront by one step. Shell fetch failed DNS; connector reports no open PRs. No staging, commit, publication or memory update. Next: run the new file and adjust L_MAX/angular/time resolution; later feed actual FDTD sphere histories through the same modal API.

## 2026-11-27T01:33:44-05:00 | project-progress-reference-style-start

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. User explicitly selected reformatting the entire electromagnetic project report to match /Users/mark/Desktop/course_note/iterative_method/finalproject/physical_informed_iter_solver.pdf. Scope is typography and page layout only; preserve the English report's 26 November content, equations, results and figure assets.
- Inspected project instructions, target LaTeX, existing dirty Git state, recent records and the seven-page reference PDF. Reference uses Letter paper, 12-point Palatino text/math, scaled Helvetica headings, approximately 0.9-inch margins, thin black rules and centered page numbers. No original reference .tex was found in its folder. Connector inspection found no open PRs; no fetch/pull, staging or publication is needed for this local document task.
- Backups of the source/PDF/ZIP/README and shared records are in /tmp/cem-report-restyle.Tlyarv/before/. SHA-256 baseline covers 29 pre-existing numerical/source, figure and protected instruction files. Existing dirty implementation files are preserved; no new attribution is inferred.
- Files in scope: docs/PROJECT_PROGRESS_DRAFT.tex, docs/PROJECT_PROGRESS_DRAFT.pdf, docs/PROJECT_PROGRESS_LATEX.zip, docs/PROJECT_PROGRESS_LATEX_README.md, docs/PROJECT_STATUS.md and docs/TIMELINE.md. Initial formatting retains all 27 displayed equations and six table bodies byte-for-byte and the same three image paths.
- Next: compile, inspect every rendered page, compare retained content and hashes, independently compile the packaged source, then record the verified result.


## 2026-11-27T01:42:22-05:00 | project-progress-reference-style-complete

- Actor/recorder: Codex for Xiaodi; main, base 0fcf6f1. Reformatted the whole existing electromagnetic project report to follow physical_informed_iter_solver.pdf. Updated docs/PROJECT_PROGRESS_DRAFT.tex, docs/PROJECT_PROGRESS_DRAFT.pdf, docs/PROJECT_PROGRESS_LATEX.zip, docs/PROJECT_PROGRESS_LATEX_README.md, docs/PROJECT_STATUS.md and this timeline. The 26 November snapshot date, scientific wording, equations, numerical results and original images are preserved; no recent grid-dispersion discussion or later spherical benchmark results were inserted.
- Layout: 12-point Palatino text/math on Letter paper with 0.9-inch margins, scaled Helvetica headings, centered title/abstract, thin black rules and plain centered page numbers. Removed forced section breaks and colored table striping; retained natural flow with short pagination guards for an equation introduction, the code-map table and a reference entry. Original reference LaTeX was unavailable, so the preamble was reconstructed from the supplied PDF's fonts and visible layout.
- Build dependencies: installed the missing standard palatino, mathpazo and helvetic font packages into the existing TinyTeX tree from inspected HTTPS CTAN archives, using approved sandbox escalation; no TeX Live upgrade. Latin Modern monospace uses existing font files. The README documents the required standard packages and local/Overleaf builds.
- Verification: pdfLaTeX compiled twice successfully. All 15 rendered pages were visually inspected; the final changed pages were re-inspected while unchanged renders remained byte-identical. No overfull boxes, missing glyphs, undefined references or off-page text; harmless underfull spacing notices remain. Normalized source-body comparison confirms unchanged wording and mathematics; all 27 displayed equations and six table bodies match the original exactly, and the three image paths and assets are unchanged. All 29 protected file hashes match /tmp/cem-report-restyle.Tlyarv/protected_hashes.json.
- Portability: the ZIP contains the editable .tex, README and the three project_progress_figures PNGs. It was extracted into /tmp/cem-report-restyle.Tlyarv/portable and independently compiled twice with only those files and the standard TeX installation. Its per-page extracted PDF text matches the reviewed PDF. The final PDF contains three raster images; mathematical text remains native LaTeX. Key reported values 0.5168, 0.5195, 0.7147 and 0.6342 are present.
- Deliverable: PDF 716,804 bytes, SHA-256 6fe554631cbcd9539a35a67fb0c7a71494c5e44abe6b8dca0d045614c9e12a41; ZIP 571,629 bytes. Backups are in /tmp/cem-report-restyle.Tlyarv/before/. No solver edits, simulation or test-suite rerun, staging, commit, publication or memory update. The existing .tex remains the editing entry point; upload the ZIP to Overleaf with pdfLaTeX to continue editing.


## 2026-11-27T01:54:25-05:00 | current-spectrum-cleanup-start

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User requests cleaner FFT code and justification for J(x,t)=F(x)g(t). Scope: src/fdtd/freq.py, temporal-factor extraction and corrected waveform comments in src/fdtd/fdtd_3d.py, and shared records. Preserve current-spectrum return arrays and the actual cosine waveform. Existing dirty files retained; the sine comment/cosine implementation discrepancy predates this task, with authorship not inferred. Backups and source hashes: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-cleanup-d_w5v0zg. Remote fetch failed DNS; no publication requested. Verify saved pre-edit outputs and Fourier separability without running FDTD.


## 2026-11-27T01:55:58-05:00 | current-spectrum-cleanup-complete

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. Changed src/fdtd/fdtd_3d.py, src/fdtd/freq.py, docs/PROJECT_STATUS.md and docs/TIMELINE.md. Extracted the actual cosine-based g(t) into current_waveform(t), corrected stale sine/position-phase comments, shortened FFT documentation and named the existing factor-eight padding. Return-array order and generic custom_current sampling remain compatible. No physics settings or Yee update changes.
- Justification: time Fourier transformation factors the time-independent F(x) out of the integral or discrete sum. Nonzero components share g's spectral shape; zero components contain no signal. The pulse envelope and duration are part of g, so CUSTOM_FREQUENCY alone does not specify its spectrum. Finite-record/aliasing limitations and signed-component transforms remain documented.
- Actual checks: saved pre-edit implementation versus refactor agrees bitwise for current at three probes over 121 times and all four FFT arrays at dt/end=(.001,2) and (.007,1.1). At center, half-radius and outside support, J_hat=F*g_hat passed rtol1e-12/atol1e-15. FFT values match a direct complex-exponential sum at dt=.1/end=.8 with the same tolerances. Invalid sampling tests passed. yee_solver.solve was replaced by a raising sentinel during checks, so no simulation ran.
- Plot verification: the bundled Python lacks Matplotlib; the existing /Users/mark/miniconda3/envs/sci/bin/python successfully rendered current_spectrum.png in the temporary backup directory and the image was visually inspected. No dependency installation or production plot overwrite. All other Python file hashes match the snapshot in /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-cleanup-d_w5v0zg. git diff --check passed. Remote fetch failed DNS; connector PR search returned none. No commit, push, full solver run or broad test-suite rerun.


## 2026-11-28T13:59:28-05:00 | direct-waveform-fft-start

- Actor/recorder: Codex side conversation for Xiaodi; main at 0fcf6f1. User explicitly requested changing the FFT to use g(t) directly. Scope: src/fdtd/freq.py, only save_current_spectrum in src/fdtd/plot_fields.py, the matching src/README.md section, and shared records. No solver/source changes or Git publication.
- Inspected current source, callers, Git status/diffs and prior records. Existing dirty analysis, extraction, direct-integral, dipole tests/scripts, source settings and reports remain outside scope. Intervening authorship is unknown. Observed saved DT=.00001 and ZERO_PADDING=16; preserve them along with F_MAX=30 and END_TIME=None.
- Reuse current_waveform(t); remove spatial sampling and return one-dimensional waveform/spectrum arrays. Save two dark panels for g(t) and its transform. Backups/source hashes: /private/tmp/waveform_fft_cxy5wv55. No Git-state mutation; remote review uses the read-only connector.


## 2026-11-28T14:00:54-05:00 | direct-waveform-fft-complete

- Actor/recorder: Codex side conversation for Xiaodi; main at 0fcf6f1. Changed src/fdtd/freq.py, only save_current_spectrum in src/fdtd/plot_fields.py, the current-frequency section in src/README.md, docs/PROJECT_STATUS.md and this timeline. Regenerated src/outputs/current_spectrum.png; previous image backed up at /private/tmp/waveform_fft_cxy5wv55.
- Direct g(t) sampling replaces spatial custom_current probes. Removed point argument and three-component loop; outputs are one-dimensional g and complex dt*rfft(g). Positive frequencies are not doubled. Plot now has two dark panels with short g(t)/g_hat labels. Source waveform, solver, saved sampling/padding/display settings and unrelated edits remain unchanged.
- Verification: known DC=.4, cosine coefficient=.5 and sine coefficient=-.125j passed at dt=1/256 over one time unit; explicit exponential-sum comparison, zero signal and invalid sampling checks passed. Actual main run sampled 200000 times over [0,2), producing 1600001 complex spectrum values. Analytic saved-waveform checks give g_hat(0)=.25 and g_hat(2)=-.125 within 1e-12. Plot rendered and visually inspected. Raising sentinels prevented any custom_current or Yee solve call. Source hashes show only freq.py and plot_fields.py changed; all plotting code outside the requested function is byte-identical. AST parsing and git diff --check passed.
- Remote check: read-only GitHub connector returned no open PRs. No fetch, index update, commit, push or memory change; this side task intentionally preserves Git state. These local interface changes require separable J=F(x)g(t); F_MAX is only a plot range.


## 2026-11-28T14:53:27-05:00 | waveform-energy-cutoff-start

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User requests an integral-based 99% spectral-energy cutoff in freq.py. Current direct scalar g(t) interface is preserved. Observed DT=.1 differs from the prior recorded .00001; authorship unknown, preserve this saved setting. Scope: src/fdtd/freq.py, only save_current_spectrum in src/fdtd/plot_fields.py, focused tests, src/README.md, shared records and regenerated current_spectrum.png. Compute cumulative trapezoidal integral of abs(g_hat)^2 over the resolved positive-frequency band, not the plot range. Zero signal has no defined relative cutoff. Backups/hashes: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-energy-wpljo6ie. Verify analytic integrals, source sampling refinement and plotting without running FDTD.


## 2026-11-28T14:54:56-05:00 | waveform-energy-cutoff-complete

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. Changed src/fdtd/freq.py, only save_current_spectrum in src/fdtd/plot_fields.py, src/README.md, docs/PROJECT_STATUS.md and this timeline; added src/tests/test_current_spectrum.py; regenerated src/outputs/current_spectrum.png. Existing direct g(t) sampling, DT=.1, END_TIME=None, F_MAX=30 and ZERO_PADDING=16 retained. The pre-task DT change is documented without inferred authorship.
- energy_cutoff computes cumulative trapezoidal integrals of abs(g_hat)**2, normalized over the full resolved positive-frequency band. Scaling amplitudes before squaring cancels in the ratio. ENERGY_FRACTION=.99 selects the first frequency node meeting the target. No signal filtering or FFT output change; zero input returns an undefined cutoff (None). The optional third plot panel shows retention and marks the target/cutoff. F_MAX has no role in normalization.
- Verification: four unittest cases passed in .120s; independent constant/linear-density integrals on nonuniform grids, scale and phase invariance, first crossing, zero and invalid inputs. All four current_spectrum outputs match the pre-edit version bitwise. For DT=.1/.05/.025/.001, selected cutoff=2.53125 with retention .9915056776080776/.9907701978400012/.9907252712816488/.9907222985993195. Positive-band doubled trapezoidal energy equals time-domain dt*sum(g**2)=.09375 to floating-point precision. Raising sentinels confirmed neither custom_current nor yee_solver.solve ran.
- Actual main run: 20 waveform samples over [0,2), Nyquist5; printed cutoff2.53125 and retained99.1506%. Regenerated plot visually inspected. All unrelated Python source hashes match the backup at /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-energy-wpljo6ie; plotting code outside the requested function matches exactly. git diff --check passed. Fetch failed DNS; connector found no open PRs. No staging, commit, push, memory update or solver experiment.
- Limit: this is 99% of resolved sampled-signal spectral energy, not a guarantee of full continuous-source or field accuracy. The user may change ENERGY_FRACTION and should check time sampling and pulse coverage for a new source. The cutoff is rounded upward to a frequency node; zero padding changes that quantization, not the data resolution.


## 2026-11-28T15:11:48-05:00 | phase-grid-spacing-start

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User requests ordinary phase-based grid-spacing estimation, leaving PML treatment as-is. Add editable phase tolerance5 degrees, propagation distance.325 and homogeneous wave speed1 to freq.py, using fdtd_3d.CFL and the computed energy cutoff. This estimates h; do not rewrite solver settings. Observed intervening saved FFT settings DT=.0001 and ENERGY_FRACTION=.9999; preserve them and correct stale 99% labels. Authorship unknown. Scope: freq.py, percentage labels in save_current_spectrum, focused tests, src/README.md, status/timeline and regenerated spectrum PNG. Backups/hashes: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-grid-spacing-7x19c5vu. Prior remote fetch blocked by DNS; no publication requested.


## 2026-11-28T15:13:00-05:00 | phase-grid-spacing-complete

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. Updated src/fdtd/freq.py, two percentage-label strings in src/fdtd/plot_fields.py, src/tests/test_current_spectrum.py, src/README.md, docs/PROJECT_STATUS.md and this timeline; regenerated src/outputs/current_spectrum.png. Added estimate_grid_spacing(f_max, phase_tol_deg, distance, wave_speed, cfl), inverting the leading-order phase formula with the grid-axis directional factor1 and S^2=cfl^2/3. Defaults are5 degrees, distance.325 and c1; fdtd_3d.CFL is read live. Print estimated h without changing solver or PML settings.
- Preserved intervening saved DT=.0001, ENERGY_FRACTION=.9999, padding16, record2 and displaylimit30. Corrected stale 99% comment and percentage formatting so99.99% is not rounded to100%. The 99% unit test now passes its fraction explicitly, independently of user-editable defaults.
- Verification: all six focused unittest cases passed in .039s. New tests compare the estimate against the exact axis dispersion relation for .01-degree tolerance (rtol1e-3), verify tolerance/distance/frequency scaling, and reject invalid inputs. Existing integral tests remain passing. All four FFT arrays and the energy-cutoff result are bitwise unchanged from the pre-edit version. Actual main run:20000 samples, Nyquist5000, cutoff4.75 cycles/time, retention99.9903%, shortest retained wavelength.210526, estimated h=.018620316. Plot rendered and visually inspected. Raising sentinels verified no custom_current or Yee solve call.
- Preservation: all unrelated Python source hashes match /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-grid-spacing-7x19c5vu; plotting changes verified as exactly two string replacements. git diff --check passed. Prior fetch blocked by DNS; fresh connector PR inspection returned none. No staging, commit, push or memory update. This estimate assumes a homogeneous cubic grid, small numerical dispersion and CFL-limited time step; it does not certify source resolution, PML, interpolation or total field error.


## 2026-11-28T15:14:55-05:00 | material-speed-grid-start

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User requests deriving wave speed from epsilon and mu extrema. Replace manual WAVE_SPEED in freq.py by sampling epsilon on native E grids and mu on H grids using yee_solver.sample_material, with conservative speed bounds from separate extrema. Use slow bound for wavelength and fast bound for CFL, including their ratio in the phase formula. Scope: freq.py, focused tests, src/README.md and shared records; keep material functions, solver and PML unchanged. Prior dirty work preserved. Backups/source hashes: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/freq-material-speed-w2k_8zix.


## 2026-11-28T15:17:34-05:00 | material-speed-grid-complete

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. Updated src/fdtd/freq.py, src/tests/test_current_spectrum.py, src/README.md and shared status/timeline. Removed manual WAVE_SPEED; sampled epsilon and mu at their native Yee locations using sample_material. Conservative separate-extrema speed bounds now feed wavelength and CFL respectively; the phase factor includes (c_min/c_max)^2.
- Verification: all nine focused tests passed, including exact axis-dispersion comparisons for three speed ratios, material extrema, native sampling shapes and energy-integral checks. Actual main run: cutoff4.75, retained99.9903%, speed bounds(1,1), h=.018620316. An in-memory epsilon4 sphere/background1 with mu1 yields(.5,1) and h=.005724142833. Homogeneous outputs agree with the old formula at speeds .5,1,2; all four FFT arrays are bitwise unchanged. Regenerated PNG is byte-identical.
- Sentinels prevented solver/current calls. Pre-task Python hashes show only freq.py and test_current_spectrum.py changed; source, solver, PML and plot_fields remain unchanged. Separate extrema are conservative bounds over sampled material values; unresolved material features and heterogeneous interface errors are not certified. No Git publication or memory update.


## 2026-11-28T15:21:56-05:00 | auto-fdtd-grid-start

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User authorizes using spectral/material phase estimate to select the actual fdtd_3d grid. Scope: src/fdtd/fdtd_3d.py, src/fdtd/freq.py, focused tests, src/README.md and shared records. Saved NX=NY=NZ=50 differs from the previous 100; authorship unknown, preserve as manual/initial sampling setting. Other dirty work stays untouched. Add explicit automatic setup before main solve, with a manual switch; preserve get_simulation_settings as a side-effect-free reader for analysis scripts. Recompute PML cells from physical thickness. Backup: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/auto-fdtd-grid-5xhcwimq. Remote fetch failed DNS.


## 2026-11-28T15:23:28-05:00 | auto-fdtd-grid-complete

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. Changed src/fdtd/fdtd_3d.py, src/fdtd/freq.py, src/README.md, docs/PROJECT_STATUS.md and docs/TIMELINE.md; added src/tests/test_auto_grid.py. AUTO_GRID=True applies configure_grid() in main before solver settings are read. Source/material functions, outer box and solver code are unchanged. Moved fdtd_3d imports inside freq defaults/main; explicit waveform_function avoids reimporting the running script and using a different module's settings.
- Algorithm: full-pulse FFT energy cutoff; separate material-extrema speed bounds; leading-order phase h estimate; N=max(initial counts,ceil(D/h)); new-grid material resampling with accumulated conservative bounds until counts settle (eight-pass limit). Commit in-memory NX/NY/NZ and recomputed PML cells only after success. Automatic mode supports cubic boxes; manual mode preserves other shapes. get_simulation_settings remains a reader, so analysis scripts opt in explicitly. Removed the misleading import-time PML print; automatic setup prints final spacing/thickness.
- Verification: nine spectral/material/dispersion tests and five automatic-grid tests passed. The latter include one short real Yee/PML solve, correct solver settings, cutoff/geometry rejection, slow-medium refinement, manual mode and script-entry isolation. Actual saved setup selects cutoff4.75, bounds(1,1), h_limit=.018620316, cells(108,108,108), actual h=.018518519, PML22 and thickness.40740741. Nominal CFL dt bound=.01015708806907675. All four FFT arrays match the backup exactly; hashes confirm only fdtd_3d.py and freq.py changed among pre-existing Python files. git diff --check passed.
- Limits: no full-sized simulation/export, no global heterogeneous error guarantee, material features must be resolved on the initial sampling grid. PML cell rounding can shift the inner interface by less than one cell. Remote fetch failed DNS; no publication, staging or memory edit. Ready for the user's normal fdtd_3d.py run.


## 2026-11-28T15:31:23-05:00 | activate-sphere-material

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User reports SPHERE_EPSILON changed to2 but grid remained108. Verified saved sphere value2; previous default=True bypassed it and returned1 for both sizing and solver. Changed src/fdtd/fdtd_3d.py to epsilon(default=False), with explicit docstring explanation. Updated docs/PROJECT_STATUS.md and this timeline. All parameter values and geometry preserved.
- Verification: center2/exterior1/explicit-uniform1 assertions passed. Actual configure_grid prints speed bounds(.70710678,1), cutoff4.75, h_limit=.010043889, h=.01, cells(200,200,200), PML40 and thickness.4. Same callable is passed to solver. All14 auto-grid and spectrum tests passed, including the small real solver check. No full200-cubed run, publication or memory edit.


## 2026-11-28T15:50:21-05:00 | sphere-verification-start

- Codex for Xiaodi, main0fcf6f1. User authorizes sphere E/H verification against the analytic dipole, phase-tolerance-based configure_grid sizing and explicit mathematics. Preserve PML/reference functions; add a separate sphere entry used by err_analysis main. Share grid selection without modifying ordinary source/material globals for this homogeneous benchmark. Observed freq.PHASE_TOL_DEG=3 (previously5), authorship unknown, preserve. Backup: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/sphere-verification-57he0ig4. Tests and docs to be updated; no publication.


## 2026-11-28T15:56:29-05:00 | sphere-verification-complete

- Actor/recorder: Codex for Xiaodi, main0fcf6f1. Added src/fdtd/sphere_error_analysis.py and src/tests/test_sphere_error_analysis.py. Updated src/fdtd/err_analysis.py, src/fdtd/fdtd_3d.py, src/fdtd/fdtd_dipole_check.py, src/README.md, docs/PROJECT_STATUS.md and docs/TIMELINE.md. Outputs: src/outputs/sphere_verification/sphere_N87, sphere_N109, sphere_N131 (.npz/.csv), sphere_error.png and sphere_convergence.png. No changes to freq.py, source/material functions or Yee solver.
- err_analysis dispatches by ANALYSIS_MODE (sphere default, pml preserved). Shared configure_grid now accepts explicit settings/waveform/duration/tolerance/distance/PML thickness and apply=False for an isolated benchmark; no-argument ordinary behavior is preserved. Dipole deposition gained optional explicit center/p0/duration. The benchmark uses current p_dot spectrum, L=RADIUS, full exact homogeneous dipole fields, normalized native-grid deposition and trilinear sphere extraction. Error metrics include full and tangential area-weighted L2 norms, fixed-peak curves and trapezoidal space-time relative norms. README documents the PDE, exact solution, discrete source, energy cutoff, phase-to-h formula, weights and limitations.
- Actual selected grid with saved3-degree tolerance: cutoff3.46875, h_limit.023112323, N87, actual h.022988506, PML18. Completed N87/109/131 with159/199/239 steps over[0,2] and24x48 sphere points. Relative time-L2 percent [E,H,Et,Ht]: [.848122,.990424,.848483,.978765], [.539094,.644130,.539455,.636785], [.384180,.428583,.392810,.422101]. All errors decrease; observed orders1.73-2.24. Rendered/inspected both final plots; repaired overlapping logarithmic x tick labels. Checked saved finite metrics, h<=h_limit and endpoint agreement to floating-point tolerance.
- Tests: sphere5, auto-grid5, spectrum9 and existing FDTD-dipole5 passed (24 total). Initial execution exposed unavailable np.trapz in the installed NumPy; replaced it with explicit trapezoidal sums and successfully reran. The old nonuniform PML suite has two failures due to saved20-step implementation versus50-step test assertions; reproduced identical failures using pre-task err_analysis backup, left policy unchanged. AST checks confirm every original PML function body preserved (main renamed) and only configure_grid changed among ordinary fdtd_3d function bodies. Preexisting Python hashes changed only those three intended files. git diff --check passed.
- Limits: phase criterion is leading order, current-energy retention is not a field-error guarantee, scalar homogeneous medium only for analytic verification, PML/source/interpolation errors remain included. Default runs three refinements; use(1,) for one. No exact validation of the ordinary dielectric sphere. Fetch failed DNS; no commit/push or memory update. Ready for normal err_analysis execution.


## 2026-11-28T16:02:47-05:00 | seven-sphere-grids-start

- Codex for Xiaodi, main0fcf6f1. User requests more than three grids. Changed src/fdtd/sphere_error_analysis.py to seven default refinement factors(1,1.125,1.25,1.375,1.5,1.625,1.75); added adjacent measured orders and convergence CSV. Updated src/tests/test_sphere_error_analysis.py and src/README.md. Preserve waveform, tolerance, materials and PDE. Completing missing four simulations after checking existing saved three cases against active parameters; final plots will include all seven.


## 2026-11-28T16:08:21-05:00 | separate-sphere-entry-code-only

- Codex for Xiaodi, main0fcf6f1. User supplied err_analysis.py text and asked for a short separate sphere-convergence file, code first and user-run experiments later. Interrupted prior seven-grid run via session Ctrl-C, exit130; no subsequent FDTD experiments launched. Existing partial/completed outputs retained; seven-grid sweep not claimed finished.
- Added src/fdtd/sphere_convergence.py (76 lines), with editable uniform material/domain, sphere radius, phase tolerance, initial N, seven refinement factors and quadrature counts; main has an explicit configure/run/compare/save loop. Reuses sphere_error_analysis.py without duplicating solver/interpolation/reference code. Keeps phase-grid equations and observed-order definition in the entry docstring. Inputs reject nonfinite, duplicate or decreasing grid counts before solves.
- Updated src/fdtd/err_analysis.py to restore original standalone PML main and remove the sphere mode dispatch. Original functions match the pre-sphere backup by AST. Updated shared module docstring, src/tests/test_sphere_error_analysis.py, src/README.md, docs/PROJECT_STATUS.md and this timeline. The prior seven-grid default and convergence CSV/observed-order changes remain available through the new entry.
- Only non-experiment validation after the user's instruction: AST parsing and three tests (mocked seven-grid loop, known-power observed orders, analytic patch-area/tangential norms) passed with yee_solver.solve replaced by a raising sentinel. No new plots or experiment metrics generated. No publication or memory edit. User can now edit/run the separate convergence entry.


## 2026-11-28T16:26:25-05:00 | even-sphere-convergence-grids

- Codex for Xiaodi; user requested even grid counts. Observed saved entry tolerance6 degrees and mixed-parity N62/70/78/86/93/101/109 outputs; intervening authorship unknown. Preserved settings/results.
- Added shared even_grid_count in src/fdtd/sphere_error_analysis.py: N=2*ceil(N0*refinement/2). Entry preview/duplicate checks and actual run_check use it; spacing, time steps and PML counts derive from rounded N. Updated src/fdtd/sphere_convergence.py, src/tests/test_sphere_error_analysis.py, src/README.md, docs/PROJECT_STATUS.md and this timeline. Ordinary fdtd_3d grid selection unchanged.
- Three targeted non-simulation tests passed: solver-boundary interception, mocked seven-grid entry and known-power observed orders. yee_solver.solve forbidden by a raising sentinel. N0=62 yields62,70,78,86,94,102,110. No experiments, output regeneration, commit or publication. Even parity controls centered-source alignment, not all interpolation/PML errors; user runs experiments next.


## 2026-11-28T16:29:26-05:00 | repair-even-grid-entry-preview

- Codex for Xiaodi; user reported incomplete even-grid change. Live disk inspection found sphere_convergence.py using the old ceil preview while sphere_error_analysis.run_check retained even rounding. Cause of intervening file state unknown; previous final claim of consistency did not match this state.
- Corrected src/fdtd/sphere_convergence.py to use shared even_grid_count for printed counts and duplicate validation, and corrected its formula docstring. Strengthened src/tests/test_sphere_error_analysis.py to assert the printed list and reject duplicate even counts before solving. Preserved tolerance6 and other settings.
- Three targeted non-simulation tests passed: preview/routing, duplicate rejection and actual solver-boundary interception; yee_solver.solve was forbidden. No simulations, plot regeneration or publication. Updated docs/PROJECT_STATUS.md and this timeline.

## 2026-11-28T16:55:10-05:00 | scientific-presentation-figures

- Codex for Xiaodi. User requested scientific, formal figures suitable for presentation. Added src/fdtd/figure_style.py and src/scripts/refresh_presentation_figures.py; updated src/fdtd/plot_fields.py, src/fdtd/sphere_error_analysis.py and documentation. Shared white backgrounds, mathematical labels, accessible colors, line/marker distinctions, restrained grids and 300 dpi PNG/vector PDF export. Numerical routines and experiment settings preserved; HTML viewer unchanged.
- Replotted fifteen saved-result figures under src/outputs/presentation/, with separate experiment folders, README and SHA256 source manifest. Active sphere CSV selects existing N68/78/86/94/102/112/120 cases; stale unrelated NPZ files are not included. Sphere errors displayed as percent and convergence fits labeled. Current-source FFT recomputed from current settings, explicitly separate from dipole benchmark data. Original result files and plots retained. A ZIP contains the presentation collection.
- Verification: four Python files parsed; refresh completed with yee_solver.solve replaced by a raising sentinel; all plotted sphere coordinates/values matched saved arrays (percentage conversion only), arrays unchanged, rcParams restored. Tiny synthetic two-frame renderer exported PNG/PDF/GIF successfully. Source hashes verified. All fifteen PDFs passed Poppler single-page/text checks. All PNGs inspected in a contact sheet, six also at full size, convergence in grayscale and PDF rendered with Poppler. Fixed sparse convergence ticks and crowded sphere-geometry labels during review.
- No FDTD experiment, numerical smoothing or deletion of data points. No new physical accuracy or speedup claim. Existing volume animations and final PML slices cannot be regenerated without raw frames; their new style applies on a future run. No commit, publication or memory edit.


## 2026-11-28T17:01:32-05:00 | mathematical-project-summary-start

- Codex for Xiaodi; main0fcf6f1. User requests a concise English project summary with detailed rigorous mathematical derivations, LaTeX and compiled PDF in docs. Preserve the earlier dated draft; create docs/PROJECT_SUMMARY.tex, PDF and self-contained assets. Read live solver, direct integral, analytic dipole, modal and grid-selection implementations.
- Observed new local sphere entry settings PHASE_TOL_DEG=10 and CFL=.95 and saved sweep N48/54/60/66/72/78/84, different from the preceding presentation snapshot. Authorship unknown; retain them and freeze a report-specific evidence snapshot. Existing dirty files preserved. Git fetch failed DNS for github.com; report based on local evidence. No FDTD runs or publication planned.


## 2026-11-28T17:09:16-05:00 | mathematical-project-summary-complete

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. Created docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY.pdf (17 pages), docs/PROJECT_SUMMARY_README.md, docs/PROJECT_SUMMARY_LATEX.zip and docs/project_summary_assets/ (frozen CSV/NPZ records, generated sphere table, four PNG/PDF figure pairs and SHA256 manifest). Added src/scripts/prepare_project_summary.py. Updated docs/PROJECT_STATUS.md and this timeline. Preserved the earlier PROJECT_PROGRESS_DRAFT files and all numerical source/settings/output records.
- English narrative summarizes completed work; detailed mathematics derives staggered updates, the implemented auxiliary PML recurrence, distributional surface sources/signs, retarded Green potentials and differentiated kernels, quadrature/interpolation, exact dipole fields and normalized deposition, spectral cutoff and 3D phase-spacing expansion, radial Maxwell modes and causal rational transfer. Distinguishes one-way reconstruction, analytic-input modal validation, heterogeneous support and unverified coupling/efficiency claims.
- Snapshot uses active N48/54/60/66/72/78/84 data with phase tolerance10 degrees and CFL.95. Matching NPZ metadata/metrics checked; report plots regenerated without solving. Earlier N120 FDTD-integral and exact-input integral/modal results retained as separate cases. Checked all six reported observer percentages against frozen archives and all source snapshot hashes.
- Verification: five existing tests passed (moment derivatives/support, nonunit Maxwell curl residuals, exact-field causality, vector-harmonic orthonormality/tangency, nonunit dual-polarization/polar-observer reconstruction); yee_solver.solve forbidden. LaTeX built twice, all17 pages rendered/inspected, mathematical glyph defect corrected by boldsymbol for Greek vectors, no remaining missing-reference/character or overfull/underfull warnings. Portable ZIP independently compiled twice and extracted text matched all17 reviewed pages. No new FDTD experiments; targeted analytic checks did not replace archived results.
- Remote fetch failed DNS. No commit/push, publication or memory edits. Document uses current local evidence; refresh script updates assets/table only, so future parameter changes require review of narrative values before rebuilding.


## 2026-11-28T17:28:41-05:00 | jin-pml-exposition-start

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User requests the textbook PML formulation because report section 2.3 is too abstract. Inspected supplied Jin (2010), Section 8.5.3, printed pages 323,325–327, and src/fdtd/yee_solver.py. The implementation already matches Jin equations 8.5.78–8.5.83; rewrite the exposition using E,H,D,B rather than change solver physics. Preserve all existing dirty work and frozen numerical evidence. Local documentation-only change; no simulation or publication.


## 2026-11-28T17:30:22-05:00 | jin-pml-exposition-complete

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. Updated docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY.pdf (20 pages), docs/PROJECT_SUMMARY_README.md, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_STATUS.md and this timeline. Replaced the abstract PML recurrence with Jin section 8.5.3 auxiliary E/H/D/B derivation, matching/decay example, all four centered x-component updates, cyclic extension, code scaling and attenuation design. Added precise textbook equation/page citations. Reduced bibliography font locally to avoid a one-entry final page.
- Verified original report text outside the PML section and bibliography is unchanged. Checked supplied textbook PDF printed pp.326–327 visually and source equations on pp.323,325; algebraic comparison with actual _pml_step for three nonunit/unit backgrounds, E/H branches, all cyclic components and zero-loss limit passed (max absolute difference8.88e-16). No FDTD solve or reflection measurement.
- PDF compiled without unresolved references, missing glyph, overfull or underfull warnings. Revised pages3–7 visually reviewed; remaining shifted pages8–20 checked via rendered contact sheet and final bibliography at larger size. Pages1–2 source unchanged. Source ZIP independently compiled through three passes, extracted text identical; archive entries verified against current files. Frozen results/assets and solver code unchanged. No publication, commit or memory modification.


## 2026-11-28T17:57:27-05:00 | variable-sphere-self-convergence

- Actor/recorder: Codex for Xiaodi; main at 0fcf6f1. User requests a new file comparing h,h/2,h/4 with variable epsilon and manageable grids. Read current rules, shared context, solver, sphere sampling and normalized dipole source. Preserved existing dirty work and all previous results. Added src/fdtd/nonuniform_sphere_convergence.py and src/tests/test_nonuniform_sphere_convergence.py; updated src/README.md, docs/PROJECT_STATUS.md and this timeline.
- Defaults N24/48/96; fixed C2 eps bump 1 to1.2; nested time steps, common time nodes, native Yee interpolation and solver-aligned H. Fixed PML thickness/interface, source moment, sphere and time window. Output NPZ/CSV and two PNG/PDF figure pairs; observed p from pair differences with one normalization, conditional Richardson estimate distinguished from true error. No phase-grid automatic sizing and no analytic homogeneous reference.
- Four targeted tests passed: synthetic known order/estimate, material/plan, mocked routing/interpolation, temporary output pipeline. Synthetic values are not measured FDTD results. Actual variable-epsilon N24 one-step smoke test (T=.02, eight sphere points) passed finite/shape checks. No production refinement experiment or persistent numerical result created, no solver/uniform benchmark edits, no publication. User runs the full experiment next.


## 2026-11-28T18:02:40-05:00 | shared-config-self-convergence-correction

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. User rejected the independent benchmark and requires fdtd_3d settings plus shared grid configuration. Corrected src/fdtd/nonuniform_sphere_convergence.py and src/tests/test_nonuniform_sphere_convergence.py; updated src/README.md, docs/PROJECT_STATUS.md and this timeline. Actual entry is fdtd_3d.configure_grid, not a grid_config file. Uses get_simulation_settings and configure_grid(apply=False); preserves actual current/material functions, box/CFL/time/PML, even-rounds the base plan and refines2/4. Physical PML and common time samples remain fixed. Sphere geometry follows field_extraction.
- Removed separate dipole/bump parameters and hardcoded grids. Reads speed bounds on all levels for nested stable timesteps, stores shared-plan diagnostics and configuration source snapshots. Saved fdtd_3d SPHERE_EPSILON remains1; informed user this is homogeneous and can be changed there to1.2. No physical parameter changed on disk.
- Two updated tests passed using actual planner invocation, identity/forwarding assertions, nested grids/time/PML, native interpolation, known synthetic order and temporary NPZ/CSV/plot output checks. Actual N24 one-step smoke with temporary eps1.2, T=.02 and phase180 passed; these temporary test settings are not production recommendations. No full convergence run, no measured order claim, no publication. Previous independent benchmark description is superseded by this correction.


## 2026-11-28T18:09:31-05:00 | gentle-three-grid-refinement

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. User accepts replacing costly h/2,h/4 with ratio1.25. Updated src/fdtd/nonuniform_sphere_convergence.py, src/tests/test_nonuniform_sphere_convergence.py, src/README.md, docs/PROJECT_STATUS.md and this timeline; preserved shared fdtd_3d/freq settings and existing results.
- REFINEMENT_RATIO1.25 controls three even-rounded interior grids from the shared base plan. Fixed physical bounds/sphere; whole-cell PML extension varies outer-wall position by less than one fine cell while retaining at least the base thickness. This avoids shifting the physical domain when fractional PML counts are impossible. Actual spacing/bounds/cells saved. Common timestep meets the finest CFL bound; no temporal interpolation or proportional-time refinement claim. Observed p solves the actual unequal-spacing ratio equation with removable zero-order limit. Conditional estimate excludes shared time error; labels/CSV now say coarse/medium/fine.
- Four targeted tests passed: shared configuration and routing/native interpolation, unequal-ratio known positive/negative orders, mesh/PML/no-PML geometry, and temporary output generation. Real shared-source/material solver smoke checks ran one timestep each on N24/32/38 using temporary T=.02, eps1.2 and phase180; finite outputs at identical times. These are smoke settings, not production recommendations or a measured convergence experiment. No full run, publication or memory edit.


## 2026-11-28T18:10:56-05:00 | sphere-convergence-console-progress

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. User requests progress bars. Updated src/fdtd/nonuniform_sphere_convergence.py to use the existing Yee on_progress callback: level1/3–3/3, grid dimensions, bar, completed steps, percent, elapsed stepping time and ETA; console refresh throttled to0.5s. Initialization has a separate message; exceptions/interruptions finish the display line. No new dependency or numerical setting change. Updated docs/PROJECT_STATUS.md and this timeline.
- Validation: actual variable-epsilon N24 one-step run emitted initialization,0%,100%,elapsed and ETA. Repeated with callback removed and verified E,H,times identical elementwise. Temporary T=.02/eps1.2/phase180 smoke settings only; no full sweep or production results created.


## 2026-11-28T18:34:16-05:00 | enforce-extraction-sphere-clearance

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. User requires a sufficiently large outer extraction sphere. Updated src/fdtd/nonuniform_sphere_convergence.py and src/tests/test_nonuniform_sphere_convergence.py; src/README.md, docs/PROJECT_STATUS.md and this timeline. No edits to fdtd_3d, freq, field_extraction or saved experiment data. Observed current eps sphere1.5, source radius.05, energy99%, phase1deg; authorship of changed settings unknown and preserved.
- New geometry selection uses b=max(source radius, material-center offset+material radius), delta=max cell diagonal, d=nearest physical wall. Enforces b+delta<R<d-delta; automatic midpoint maximizes the smaller available gap. Rejects unsafe manual radius and insufficient space before simulation. Reuses near-to-far exterior_materials to check native epsilon/mu collar/exterior on all meshes; saves safety metadata. Applies to this convergence entry, not silently to other benchmarks.
- Six targeted tests passed: prior shared routing/order/output checks plus all eight interpolation corners for all six components on all three N136/170/216 meshes, too-small/too-large/manual/no-gap/offset-material cases, and extra contrast outside declared geometry. Live preflight selected R=.4441176471 with allowed (.3254713354,.5627639587), retaining N136/170/216 and common dt. No FDTD solve, experiment overwrite or publication. Checks are geometric and sampled-material guarantees; no detection claim for unresolved features or new measured convergence claim.


## 2026-11-28T18:47:59-05:00 | summary-course-textbook-notation

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. User requests familiar learned formulas and notation. Read supplied lecture note 2.pdf Sections8–10 and Schneider Chapter14 Sections14.2–14.3; retained previously source-checked Jin PML. Preserved unrelated dirty code/results. Remote fetch failed DNS; no publication or history change.
- Files: docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY.pdf, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_SUMMARY_README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md. Boundary-condition derivation replaces indicator notation; A/F/Phi potentials replace U/W/A_J/A_M. Explicit L2 metrics and field-error subtraction replace auxiliary metric symbols and abstract maps. CFL/f_max/phase-tolerance notation aligned; direction cosines expanded. Phasor signs made consistent with Jin/Schneider, explaining the course notes' opposite convention. Additional spherical propagation derivation labeled honestly.
- Verification: PDF compiled to22 pages with no unresolved references, missing glyph, overfull or underfull warnings; all pages reviewed in rendered contact sheets, changed potentials/phase/error/bibliography reviewed larger. Fixed short orphan pages. Independent ZIP three-pass build produced identical extracted text. All23 archive entries checked; frozen asset bytes identical to preceding archive. Explicit Maxwell kernels and whole dipole section compared unchanged against prior source.
- Limits: exposition-only revision; no FDTD experiment, new convergence claim or solver change. Source numerical snapshot remains the prior uniform dipole evidence. Higher-order modal implementation remains additional derived material rather than a textbook quotation.


## 2026-11-28T23:33:59-05:00 | nonuniform-grid-labels-and-latest-results

- Actor/recorder: Codex for Xiaodi; main0fcf6f1. User requests mesh counts in plots and explanation of interface smoothing/PML presentation scope. Observed completed136/204/306 run, ratio1.5 (previous user/run edit, exact authorship not inferred), common558 steps and sphereR0.4441176471. Read actual native-Yee material sampling and primary Meep smoothing/PML documentation.
- Changed src/fdtd/nonuniform_sphere_convergence.py save_plots signature to accept actual saved grid counts; labeled all pair legends and total-count/PML context. Regenerated src/outputs/nonuniform_sphere_convergence/sphere_difference.png/.pdf and convergence_comparison.png/.pdf from matching saved NPZ records only. Updated docs/PROJECT_STATUS.md and docs/TIMELINE.md. Preserved NPZ/CSV, other settings and source code.
- Verification: common times/geometry verified across all three archives; E/H finite; recomputed metrics match CSV to1e-10 relative tolerance; p(E,H,Et,Ht)=1.77146,1.74988,1.76068,1.73974. Both PNGs visually reviewed. Existing test_known_order_and_output passed using mocked solves and temporary outputs. No new production FDTD solve.
- Limits: self-convergence does not establish absolute error or isolate interface/PML effects. Discussed anisotropic subpixel smoothing as possible future work, not implemented. PML may be brief in main presentation with formulation/parameters cited and sensitivity evidence or limitation retained; no PDF edits requested or made this turn.


## 2026-11-28T23:46:45-05:00 | concise-seven-page-project-report

- Actor/recorder: Codex for Xiaodi; base main0fcf6f1. User requests a simple report with less derivation, brief PML and an explanation of spherical harmonics. Preserved unrelated dirty work. Replaced 22-page exposition with seven pages; retained familiar potentials, grid estimate, exact dipole reference, error definitions and limits. No solver changes or new experiments.
- Files: docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY.pdf, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_SUMMARY_README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md. Added docs/project_summary_assets/nonuniform_manifest.json, nonuniform_sphere_difference.pdf and data/nonuniform_convergence.csv, data/nonuniform_fdtd_3d_snapshot.py.txt, data/nonuniform_freq_snapshot.py.txt, data/nonuniform_field_extraction_snapshot.py.txt. Older frozen assets preserved.
- Latest nonuniform table/figure use only136^3/204^3/306^3 and distinguish self-differences from exact errors. Archived summary/config snapshots and hashes of original large NPZ records; no copying of large nonuniform histories into source ZIP. Spherical modes remain an exact-input benchmark; same-FDTD-input comparison is future work.
- Verification: seven-page PDF compiled without overfull/underfull, missing-character or reference warnings; rendered pages inspected, short overflow pages removed. Portable ZIP independently compiled three times and extracted text matches delivered PDF. Both evidence manifests verified against frozen assets/source-only NPZ hashes. No new FDTD run, publication or memory edit.


## 2026-11-29T00:00:21-05:00 | mu-one-direct-report-overleaf-sections

- Actor/recorder: Codex for Xiaodi, main0fcf6f1. User defers spherical expansion, requests a coherent workflow from initial assumptions with mu(x)=1, and visible/editable sections in Overleaf. Preserved all unrelated changes and existing modal code/data. Remote not re-fetched for this local-only documentation task; no publication.
- Files: docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY.pdf, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_SUMMARY_README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md; new docs/project_summary_sections/00_overview.tex,01_model.tex,02_grid.tex,03_fdtd.tex,04_surface.tex,05_exterior.tex,06_verification.tex,07_uniform_results.tex,08_nonuniform_results.tex,09_scope.tex,10_references.tex.
- Main file now inputs ordered section files with numbered headings, labels, a clickable contents page and bookmarks. Specialized Maxwell/Yee/potentials/dipole notation consistently to normalized mu=1, distinguished variable epsilon(x) from homogeneous epsilon_b and its speed c_b. Removed modal chapter/results/next-step claims from current narrative. PML remains brief. Numerical records and physics configuration are unchanged.
- Verification: eight-page PDF compiled without reference, missing-character, overfull or underfull warnings; all pages visually inspected. Independent 40-entry ZIP build completed with identical extracted text, ten TOC section entries (including references), numbered subsections and no modal discussion in PDF. Both evidence manifests verified. No new numerical test or FDTD run; no live Overleaf upload, publication or memory edit.


## 2026-11-29T00:06:39-05:00 | author-writing-scaffold-short-arguments

- Actor/recorder: Codex for Xiaodi, base main0fcf6f1. User wants to write the report themselves with section organization and marked short proofs. Converted the active report to an explicitly labeled writing template instead of rewriting submission prose or disguising assistance.
- Files: docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY.pdf, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_SUMMARY_README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md; docs/project_summary_sections/00_overview.tex through09_scope.tex (all ten existing named files). Preserved 10_references.tex. Added docs/PROJECT_REFERENCE_DRAFT.pdf and docs/PROJECT_REFERENCE_DRAFT_LATEX.zip as byte copies of the preceding complete deliverables.
- Visible WRITE/SHOW/CHECK-CITE prompts, searchable TODO comments, P1--P6 (P5a/P5b) with starting equations and targets. Authors supply arguments, interpretations and contributions. Standard PML, dipole and potential results are citation tasks. Retained numerical figures/tables exactly, no fabricated or recomputed results. Preserved mu=1 and direct-integration scope.
- Verification: eight pages, clean three-pass pdfLaTeX build, rendered and visually checked all pages; complete source ZIP independently built with identical extracted text. Confirmed seven prompt labels, unchanged figure/table environments against backed-up source ZIP, and both evidence manifests' hashes. No new FDTD/numerical tests, solver edits, live Overleaf upload or publication. Template compilation does not validate the authors' as-yet-unwritten arguments.


## 2026-11-29T00:12:35-05:00 | complete-maxwell-clean-author-outline

- Actor/recorder: Codex for Xiaodi, base main0fcf6f1. User rejects incomplete Maxwell statement and excessive instructional comments. Supersedes author-writing-scaffold-short-arguments; no attempt to disguise generated prose.
- Files: docs/PROJECT_SUMMARY.tex/.pdf, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_SUMMARY_README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md; docs/project_summary_sections/00_overview.tex through09_scope.tex (ten named files). Bibliography, previous reference backups, solver and evidence files unchanged.
- Added full physical curl/divergence system, constitutive laws, normalized mu=1 specialization with epsilon inside divergence, charge continuity, initial conditions, source-free sheet interface conditions and physical/numerical boundary distinction. Removed WRITE/SHOW/CHECK macros and all extended instructional prose. Retained section structure, mathematical anchors and evidence; brief derivation comments remain only in source. Author prose/discussion remains open.
- Verification: eight-page clean pdfLaTeX build, all pages rendered/inspected; independent extracted-ZIP compilation has identical PDF text and clean logs. No instructional macros/TODO-author blocks remain. Retained figure/table environments match the previous complete reference exactly. No numerical tests or FDTD rerun, publication or Overleaf upload.


## 2026-11-29T00:29:47-05:00 | edit-author-introduction-problem-formulation

- Actor/recorder: Codex editing Xiaodi's supplied first-section prose, base main0fcf6f1. Preserved original conceptual order rather than substituting instructional notes. Checked Meep primary Materials and quartz-dispersion documentation for finite-band material-model qualifications.
- Files: docs/project_summary_sections/01_model.tex,10_references.tex; docs/PROJECT_SUMMARY.tex (page-break placement), docs/PROJECT_SUMMARY.pdf, docs/PROJECT_SUMMARY_LATEX.zip, docs/PROJECT_SUMMARY_README.md, docs/PROJECT_STATUS.md, docs/TIMELINE.md.
- Section1.1 states normalized vacuum exterior, bounded epsilon contrast, mu=1, all four Maxwell equations and constitutive laws, zero initial fields and charge, compact spatial/causal temporal source, continuity, no-free-sheet interface conditions and their tangential/normal meaning, and causal outgoing whole-space formulation. Spatial profile uses lowercase bold f consistently with Section2 to avoid magnetic vector-potential F collision. Added material-model reference; removed obsolete empty subsections in this section only.
- Verification: nine-page PDF compiled/rendered, updated model/interface/reference pages visually inspected; independent extracted ZIP compile matches PDF text and has no missing-character, reference or box warnings. No changed numerical values, solver edits, FDTD run or account upload. Other chapter prose remains for authors.

## 2026-11-29 | near-to-far-shared-grid-selection

- Actor/recorder: Codex for the requesting user; base main 91f4cfc. Local tree was clean before this change.
- Updated src/fdtd/near-to-far-field.py: removed the fixed GRID_N=160 override. main() now calls fdtd_3d.configure_grid() when AUTO_GRID is enabled, before reading shared simulation settings. Existing grid diagnostics and PML cell sizing are retained. AUTO_GRID=False uses the configured NX/NY/NZ directly.
- Verification: imported the module and checked both AUTO_GRID branches with mocked configuration and recording functions; call order and cell forwarding passed. Stopped before solving; no full FDTD experiment, numerical accuracy claim, or publication. Remote was not fetched for this local change.

## 2026-11-29 | figure-permittivity-captions

- Actor/recorder: Codex for requesting user; retained preceding near-to-far grid edits. Added saved-data-based epsilon captions through src/fdtd/figure_style.py and plot_fields.py, sphere_error_analysis.py, nonuniform_sphere_convergence.py; near-to-far histories/reconstructions now persist material_note. Updated fdtd_3d_complex_geometric.py geometry caption and src/scripts/refresh_presentation_figures.py uniform geometry metadata.
- Uniform metadata displays its stored value; variable native Yee material arrays display sampled range (not a claim to reconstruct the full spatial function); near-to-far distinguishes the exterior coefficient. Missing legacy metadata is explicitly marked not recorded; source FFT states material is not applicable. No current-config substitution for historical experiments.
- Regenerated 15 PNG/PDF pairs and the manifest under src/outputs/presentation from archived data, without FDTD solves. Raw field snapshots/GIFs are unavailable for regeneration; their captions apply on future export. Visually inspected regenerated convergence caption. compileall and git diff --check passed; metadata checks passed. Existing six nonuniform tests pass with their assumed refinement ratio explicitly set to 1.25; their unpatched mesh-count test fails against the pre-existing default 1.5. No default ratio change made.
- Read/rendered O'Neil coauthored arXiv:2306.04473 (Figure 2) and arXiv:1810.07067 (Figures 2-4): observed compact white-background scientific plots, markers/line styles, convergence guides, and physical parameters in captions. These are paper observations, not personal preference claims. No publication or full report rebuild.

## 2026-11-29 | safe-auto-radius-near-to-far

- User reported homogeneous-exterior guard failure after automatic grid selection. Fixed src/fdtd/near-to-far-field.py auto radius to enclose actual sampled epsilon/mu contrasts and source, with a cell-diagonal extent padding and interpolation collar; upper bound respects PML and the validation probe. Explicit radii retain existing validation. Unresolved subgrid geometry remains outside the guarantee.
- Reproduced old R=0.319117647 failure for 136^3 cells and 28 PML cells. New R=0.40714771 passes the full native-material exterior check (epsilon=mu=1) and record_surface preflight. An impossible probe at (0.2,0,0) is rejected before solving. Main production solve was intercepted, not run.
- All 10 existing near-to-far tests passed, including small Yee and analytic dipole checks. No changes to source/material settings, grid selection, or prior plotting edits.

## 2026-11-29 | latex-style-plot-typography

- User requested LaTeX-style figure text. Updated shared figure_style.py to bundled STIX serif/MathText fonts, and mathematical labels in plot_fields.py, sphere_error_analysis.py, nonuniform_sphere_convergence.py, plus future exterior material captions in near-to-far-field.py. Formats legacy exterior-epsilon caption text without altering stored numeric values.
- Re-exported 15 archived-data figure pairs under src/outputs/presentation. Inspected rendered exterior-field and convergence PDFs for layout and math labels. Export succeeded and diff whitespace check passed. No production FDTD run; unarchived animations adopt changes on next export. This is Matplotlib MathText, not an external LaTeX dependency.
- Observed additional user/unknown changes in src/fdtd/fdtd_3d.py; left untouched. Existing grid/radius/metadata edits preserved.

## 2026-11-29 | muted-figure-colors

- User disliked figure colors. Updated figure_style.py to muted navy/burgundy/forest/charcoal; plot_fields.py now references shared COLORS rather than duplicated saturated colors. Sphere error sweeps use sequential Blues instead of viridis; line styles and markers remain.
- Regenerated 15 archived-data PNG/PDF pairs in src/outputs/presentation, inspected exterior-field rendering, and passed git diff --check. No numerical data, source settings, or solver changes. Unarchived field animations adopt palette on their next export.

## 2026-11-29 | far-point-dipole-verification

- User requested a distant-point FDTD-sphere/integral/exact comparison. Extended src/fdtd/fdtd_dipole_check.py: FAR_POINT=(20,5,10), shared single sphere run for old near probe and new far reconstruction; shifted times by (distance-R)/c, checked full exact pulse coverage, explicit trapezoidal relative time-L2 errors, separate far_field outputs. Retains uniform medium, matched deposited point dipole, original grid/quadrature defaults. plot_fields.py now adds recorded grid N to these comparison titles.
- Actual coarse experiments at N=48 and 64, sphere 32x64, epsilon=mu=1, R=.325, T_END=2.5, original box [-1,1]^3. Distance/R=70.501; output times [22.5879,25.0879]. E/H relative time-L2: N48 .02085721855/.02088422301; N64 .01262916380/.01263860257. Saved arrays, errors.csv and plots under src/outputs/fdtd_dipole/far_field_smoke. Errors decrease; not a complete convergence-order or PML-independence study. Default N120/256x256 production experiment not run.
- Initial smoke exposed discrete-point versus continuous-sphere time-bound mismatch and removed NumPy trapz API; fixed with continuous bound and explicit trapezoidal sums before successful reruns. Visually checked N64 waveforms; compile and diff whitespace checks passed. Preserved unrelated material/user changes.

## 2026-11-29 | dipole-shared-phase-grid-plan

- User requires far-field dipole verification to use shared grid planning including phase tolerance. fdtd_dipole_check.py now defaults GRID_N=None, INITIAL_N=24, PHASE_TOL_DEG=None (reads freq at call time); configure_grid passes uniform benchmark materials and the actual p_dot waveform into fdtd_3d.configure_grid(apply=False), with L=RADIUS. Final count rounds upward to even and PML count is recomputed. Explicit integer grids remain available for convergence tests.
- Grid diagnostics persist as grid_config_* in near/far result archives. Far observation distance is excluded from Yee dispersion design because the exterior propagation uses the retarded Green kernel.
- Verified current 99%/1-degree settings select fmax=2.325, N=90, h=.02222222, PML18. Quarter tolerance selects N180 with half h_limit; verified even rounding, no fdtd_3d global mutation, and exact cells passed to the intercepted solve. All five existing dipole tests passed (small solver/convergence/PML checks). Default 90^3/256x256 production run not performed. Preserved other work.

## 2026-11-30T01:11:15-05:00 | illustrate-existing-yee-ex-interpolation

- Actor/recorder: Codex for Xiaodi; local branch main, starting commit 91f4cfc. User requested a diagram connected to the existing interpolation code.
- Observed pre-existing changes in docs/PROJECT_STATUS.md, docs/TIMELINE.md, src/fdtd/fdtd_3d.py, fdtd_3d_complex_geometric.py, fdtd_dipole_check.py, figure_style.py, near-to-far-field.py, nonuniform_sphere_convergence.py, plot_fields.py, sphere_error_analysis.py, src/scripts/refresh_presentation_figures.py, and untracked src/scripts/plot_tangential_error.py. Some preceding entries document these paths, but current authorship is not independently established. Preserved all existing changes.
- Added src/scripts/plot_yee_ex_interpolation.py; appended this record and a focused status item. Generated local src/outputs/yee_interpolation/yee_ex_interpolation.png, yee_ex_interpolation.svg, and interpolation_check.json.
- Diagram uses illustrative h=1 coordinates and target (0.8,0.3,0.4). It shows four Ex samples at x=0.5 in one physical Yee cell, four at x=1.5 in its neighbor, and the same target in both views. It maps these planes to di=0/1, the component axes to field_extraction.py:102, and the x interpolation fraction to line 75. Physical cell boundaries remain visible.
- Verification: called the existing field_extraction.trilinear without running a solver. Ex=x returns 0.8 at the target; a multiaffine field is reproduced at five probes with measured maximum absolute error 0; all eight weights sum to 1. Rendered and inspected the PNG. Targeted diff whitespace checks pass; the full-tree check reports existing trailing whitespace at src/fdtd/fdtd_dipole_check.py:41, left unchanged.
- No solver, report mathematics, or saved simulation data changed. No FDTD run, publication, or remote refresh. The figure is a local illustration, not new convergence evidence.

## 2026-11-30T01:35:44-05:00 | preview-direct-reconstruction-sphere

- Actor/recorder: Codex for Xiaodi. Local main based on 91f4cfc. Existing local edits remain, including the untracked interpolation check and tangential-error scripts.
- Files: src/fdtd/near-to-far-field.py, src/fdtd/plot_fields.py, docs/PROJECT_STATUS.md, docs/TIMELINE.md, and local src/outputs/near_to_far_field/sphere_samples.png and sphere_samples.pdf.
- Added show_the_sphere() to normal reconstruction and a --show-sphere command to plot archived geometry. Reused the MATLAB palette and math fonts, drew solid panel frames, and moved grid, radius, sample count, and permittivity into the title. Dense spheres show a labeled subset.
- Verified both in-memory and archive calls, including that plotting does not read archived field arrays. Exported and inspected the real 125-by-125-by-125 preview and checked PDF title text. All ten existing near-to-far tests passed. The geometry export did not rerun the production simulation. Remote verification was unavailable because the GitHub host did not resolve.

## 2026-11-30T01:39:52-05:00 | illustrate-extraction-sphere-radius-selection

- Actor/recorder: Codex for Xiaodi, local main based on 91f4cfc. User clarified that the figure should illustrate the radius selection paragraph. Supersedes the reconstruction preview described above.
- Files: src/fdtd/near-to-far-field.py, docs/PROJECT_STATUS.md, docs/TIMELINE.md, and local src/outputs/near_to_far_field/sphere_placement.png and sphere_placement.pdf.
- Replaced the point plot in show_the_sphere() with a cross-section and common-scale radial bars. Illustrative lengths show both cell-diagonal clearances, the optional probe cap, and the chosen midpoint. The shared point renderer remains available to other workflows.
- Verified the command-line exports and inspected figure geometry and PDF labels. All ten near-to-far tests passed. The schematic does not use archived fields and does not change sphere selection or the solver.

## 2026-11-30T01:41:34-05:00 | render-sphere-placement-in-three-dimensions

- Actor/recorder: Codex for Xiaodi, local main based on 91f4cfc. The user asked for a 3D diagram of the radius-selection rule.
- Files: src/fdtd/near-to-far-field.py, docs/PROJECT_STATUS.md, docs/TIMELINE.md, and regenerated local src/outputs/near_to_far_field/sphere_placement.png and sphere_placement.pdf.
- Replaced the cross-section with an orthographic 3D view of the source volume, dielectric, enclosure, sampling sphere, and PML cutaway. Retained the radial ruler and used continuous geometry without sampling markers.
- Verified export through --show-sphere and inspected the PNG. No changes to the numerical code or radius-selection parameters.

## 2026-11-30T02:01:00-05:00 | label-dipole-sphere-sampling

- Actor/recorder: Codex for Xiaodi, local main based on 91f4cfc. Preserved the existing dipole run configuration and outputs.
- Files: src/fdtd/fdtd_dipole_check.py, src/fdtd/figure_style.py, src/fdtd/plot_fields.py, docs/TIMELINE.md, and regenerated local fdtd_dipole_error, dipole_fields, and reconstruction_error PNG/PDF pairs under src/outputs/fdtd_dipole/.
- Record the actual angular counts at sphere extraction and propagate them to near and far results. Titles display both counts and the total. Refinement plots label each series separately if sampling differs. Legacy far archives lack these counts, so they were left intact.
- Verified the three regenerated archived titles at 256-by-256, a new 24-cells-per-axis far check with 8-by-16 angular samples, and a mixed-count legend using illustrative data. All five existing tests pass when run with a test-only T_END=2.5 override. With the current T_END=1.5, three near-probe tests stop at their existing delayed-window guard. Targeted whitespace checks passed.

## 2026-11-30T02:10:04-05:00 | simplify-cumulative-spectral-energy-figure

- Actor/recorder: Codex for Xiaodi, local main based on 91f4cfc.
- Updated src/fdtd/plot_fields.py and regenerated current_spectrum PNG/PDF pairs in src/outputs/ and src/outputs/presentation/current_source/. The energy figure now contains one panel with the target and cutoff lines. Removed the material footer from source spectrum figures.
- Ran freq.py, verified the archived cutoff and cumulative curve against the archived spectrum, and confirmed that callers without energy data still receive the waveform and Fourier magnitude. Inspected the new PNG and PDF labels. The source, FFT, cutoff calculation, and frequency limits remain as configured.

## 2026-11-30T02:11:16-05:00 | restore-waveform-and-spectrum-panels

- Actor/recorder: Codex for Xiaodi, local main based on 91f4cfc. Corrects the preceding figure change after the user clarified that only the two headings and the material footer should be removed.
- Updated src/fdtd/plot_fields.py and regenerated the current_spectrum PNG/PDF pairs in src/outputs/ and src/outputs/presentation/current_source/.
- Restored the waveform and Fourier magnitude alongside cumulative energy. Retained the mathematical axis labels and cutoff markers. Ran freq.py, matched the archived energy curve and cutoff, and inspected the exported three-panel PNG and PDF text.

## 2026-11-30T12:07:25-05:00 | remove-source-energy-panel-heading

- Codex for Xiaodi, local main based on 91f4cfc. Removed the remaining panel heading from src/fdtd/plot_fields.py so all three panels use their axis labels. Regenerated the current_spectrum PNG/PDF pairs in src/outputs/ and src/outputs/presentation/current_source/.
- Verified the exported PDFs omit the heading and retain the waveform axis label, retained-energy label, and 99% cutoff.

## 2026-11-30T12:23:38-05:00 | document-sphere-angular-sampling

- Codex for Xiaodi, local main based on 91f4cfc. Added the angular nodes, pole treatment, and total sample count to the local report source docs/project_summary_sections/04_surface.tex.
- Verified the angle convention against the extraction code and the 48-by-48 counts against the saved far-field refinement archives for N=92, 132, and 172. The angular count is specific to that run. Verified the local report with a LaTeX draft build. No changes to the solver or Overleaf.

## 2026-11-30T12:25:51-05:00 | keep-sphere-sampling-counts-generic

- Codex for Xiaodi, local main based on 91f4cfc. Removed the run-specific 48-by-48 statement from docs/project_summary_sections/04_surface.tex at the user's request. Checked that the angular definitions and symbolic total remain.

## 2026-11-30T12:28:16-05:00 | restore-title-free-source-spectrum-plot

- Codex for Xiaodi, local main based on 91f4cfc. Observed the three panel headings and the material footer call had returned in src/fdtd/plot_fields.py. The producer of the overwrite could not be established.
- Restored the requested formatting only in save_current_spectrum(). Regenerated both current_spectrum PNG/PDF pairs and verified all three panels, the 99% target and cutoff, and the absence of the old headings and footer. Verified the presentation data against the saved archive.

## 2026-11-30T12:34:27-05:00 | simplify-sphere-sampling-preview

- Codex for Xiaodi, local main based on 91f4cfc. Added the angular counts to the geometry metadata in src/fdtd/field_extraction.py. Updated src/fdtd/plot_fields.py to show the single physical-domain view with both angular counts and no permittivity caption.
- Regenerated src/outputs/sphere_samples.png and sphere_samples.pdf with the sci interpreter. Inspected the plot and checked its PDF text for 16 rings, 32 per ring, and 512 points. All ten existing near-to-far tests passed.

## 2026-11-30T12:36:30-05:00 | show-dielectric-size-in-sampling-preview

- Codex for Xiaodi, local main based on 91f4cfc. Updated src/fdtd/field_extraction.py and src/fdtd/plot_fields.py to draw the configured dielectric at its actual center and radius. The preview's automatic radius encloses the source and material and leaves a cell diagonal on each side.
- For the current displaced material sphere of radius 0.3, the preview selects R=0.5. Regenerated src/outputs/sphere_samples.png and sphere_samples.pdf, inspected the drawing and checked the sampled radii, clearances, uniform-medium branch, and manual-radius override. No production FDTD run or configuration change.

## 2026-11-30T13:58:00-05:00 | add-dielectric-sphere-reference-to-report

- Claude for Xiaodi, local main based on 91f4cfc. Added subsection "Dielectric sphere reference" to docs/project_summary_sections/06_verification.tex, between the homogeneous dipole reference and the discrete source normalization subsection. It defines the centered dipole in a dielectric ball, the n=1 TM matching, and the transfer factor T(omega). The exterior field is the homogeneous dipole field with p replaced by p_eff.
- Checked by hand: T=1 when eps_1=eps_b; static limit 3eps_b/(eps_1+2eps_b). PROJECT_SUMMARY.tex compiles with pdflatex without errors. Not yet implemented in code, and no numerical comparison has been run. The configured material sphere is currently displaced from the source, so this reference requires a centered configuration.

## 2026-11-30T14:10:00-05:00 | unify-verification-notation

- Claude for Xiaodi. Rewrote the homogeneous-dipole and dielectric-sphere subsections of docs/project_summary_sections/06_verification.tex to match the report's notation:
  - Fourier transform as in Sec. grid, hat-g(f)=int g e^{-2 pi i f t} dt, with e^{+i omega t} components; outgoing Hankel h_1^{(2)} and the transfer factor rederived for this convention.
  - Source center written as bold c (Sec. surface) instead of x_0.
  - Ball written as eps_m / Omega_m (Sec. model); background eps_b (Sec. exterior).
  - Pulse duration written as T_s, and J = p_dot delta(x - c) stated.
  - Azimuthal unit vector written as varphi.
- Checks: SciPy gives T=1 for equal eps and the static limit 3 eps_b/(eps_m+2 eps_b). numpy-FFT synthesis of p_eff for eps_m=4 shows no acausal precursor (wrap amplitude 5e-13). The uploaded report compiles cleanly.

## 2026-11-30T14:19:46-05:00 | clean-verification-replacement-source

- Codex for Xiaodi, local main based on 91f4cfc. The pasted text duplicated the Verification heading, homogeneous dipole formulas, and final subsections. The local docs/project_summary_sections/06_verification.tex already had a single copy and now serves as the clean replacement.
- Named the homogeneous reference fields E_exact and H_exact, used the complex dipole coefficient in the dielectric derivation, and stated the time window in terms of the transmitted pulse and ringing. Kept the existing subsection structure and transfer factor.
- Compiled the local report twice in draft mode and verified all Verification labels occur once. A numerical check with a complex dipole coefficient matched the transfer factor to the two-equation interface system. No dielectric FDTD benchmark or remote editor change.

## 2026-11-30T14:51:37-05:00 | derive-homogeneous-verification-fields

- Codex for Xiaodi, local main based on 91f4cfc. Updated the local report section docs/project_summary_sections/06_verification.tex to cover the homogeneous dipole, its retarded-potential derivation with Leibniz time derivatives, and the distant observer's time-L2 comparison. Retained the previous section in a temporary backup for the later dielectric write-up.
- Included the existing fdtd_3d temporal waveform as a point-current example, distinguished from the pulse used by the saved benchmark. Checked its integral (0.25 in current units), the original benchmark's zero integral, and finite differences of the potentials against the derived fields (maximum component difference 1.47e-9 in the sampled checks). The report compiled twice in LaTeX draft mode with resolved references. The Python benchmark and saved numerical results were not modified.

## 2026-11-30T14:57:17-05:00 | shorten-homogeneous-verification

- Codex for Xiaodi, local main based on 91f4cfc. Condensed docs/project_summary_sections/06_verification.tex to the homogeneous benchmark settings, exact fields implemented in analytic_dipole_check.py, and the relative time-L2 comparison implemented in fdtd_dipole_check.py. Added the reason for using a uniform medium to verify exterior reconstruction.
- Compared the formulas and benchmark constants with the Python sources. The desktop LaTeX editor compiled PROJECT_PROGRESS_DRAFT.tex successfully after the edit.

## 2026-12-01T00:27:00-05:00 | derive-dipole-potentials-from-maxwell

- Codex for Xiaodi, local main based on 91f4cfc. Expanded the homogeneous dipole reference in docs/project_summary_sections/06_verification.tex. Derived the potentials from the source-free pair of Maxwell equations, used the Lorenz gauge to decouple the wave equations, and evaluated the retarded Green function for the point current and charge.
- Checked the signs and factors against the Maxwell equations and the dipole field expressions. The desktop editor compiled PROJECT_SUMMARY.tex, the main file that includes this section.

## 2026-12-01T00:33:03-05:00 | streamline-dipole-derivation-cross-references

- Codex for Xiaodi, local main based on 91f4cfc. Compared the supplied report PDF with the editable sections and revised docs/project_summary_sections/06_verification.tex. The point dipole derivation now references the existing Maxwell equations, charge conservation and retarded Green function. Added equation labels to docs/project_summary_sections/01_model.tex and docs/project_summary_sections/05_exterior.tex for the latter two references.
- Verified that each reference used in the section resolves to a unique label in the source. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T00:36:34-05:00 | move-retarded-potential-derivation-to-exterior

- Codex for Xiaodi, local main based on 91f4cfc. Moved the general Maxwell-to-potentials derivation, Lorenz gauge, and retarded Green function to docs/project_summary_sections/05_exterior.tex, where the volume potentials lead into the equivalent surface formulas. In docs/project_summary_sections/06_verification.tex, the homogeneous dipole now references those general equations and applies them to its point current and charge.
- Checked all equation and section references in the two chapters. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T00:47:04-05:00 | derive-wave-operator-before-defining-it

- Codex for Xiaodi, local main based on 91f4cfc. In docs/project_summary_sections/05_exterior.tex, expanded Ampere's law before introducing the wave operator, showed the substitution epsilon_b = c_b^(-2), and used the same operator notation for the vector potential, scalar potential, and Green function.
- The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T00:47:49-05:00 | state-curl-of-a-scalar-gradient

- Codex for Xiaodi, local main based on 91f4cfc. Added the curl-of-gradient identity and the simply connected domain argument to the scalar-potential paragraph in docs/project_summary_sections/05_exterior.tex. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T00:54:08-05:00 | tighten-exterior-reconstruction-prose

- Codex for Xiaodi, local main based on 91f4cfc. Shortened the explanatory prose in docs/project_summary_sections/05_exterior.tex and wrote the scalar wave equation from Gauss's law as one chain of equalities. Checked the existing labels and requested identities. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:08:59-05:00 | explain-jumps-in-equivalent-surface-problem

- Codex for Xiaodi, local main based on 91f4cfc. In docs/project_summary_sections/05_exterior.tex, connected continuity across the physical sampling sphere to the boundary conditions in docs/project_summary_sections/01_model.tex. Explained the zero-interior equivalent problem and cited Schneider Section 14.2, Figure 14.1. Added labels to the existing interface equations.
- Verified the new references and the outward-normal current signs. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:14:14-05:00 | split-interface-equation-blocks

- Codex for Xiaodi, local main based on 91f4cfc. Applied the supplied two-block interface equation layout in docs/project_summary_sections/01_model.tex with both cross-reference labels. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:20:25-05:00 | connect-electric-and-magnetic-field-potentials

- Codex for Xiaodi, local main based on 91f4cfc. Removed the figure locator from the equivalence citation in docs/project_summary_sections/05_exterior.tex and explained how the earlier electric-source field formula combines with the magnetic-source contribution in the time domain. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:23:48-05:00 | write-out-electric-and-magnetic-field-contributions

- Codex for Xiaodi, local main based on 91f4cfc. Expanded the explanation in docs/project_summary_sections/05_exterior.tex to show the electric-source fields, derive the magnetic-source fields from Gauss's and Ampere's laws, and state how their sum reduces to the earlier electric-source expression. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:25:36-05:00 | add-schneider-recommended-citation-year

- Codex for Xiaodi, local main based on 91f4cfc. Added 2010, the year specified in Schneider's recommended citation on the author's website, to the reference in docs/project_summary_sections/10_references.tex. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:29:12-05:00 | unify-scalar-potential-notation

- Codex for Xiaodi, local main based on 91f4cfc. Used phi for the electric scalar potential and phi_m for the magnetic scalar potential in docs/project_summary_sections/05_exterior.tex. Removed the redundant notation equivalences and verified the chapter's symbol usage. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T01:36:15-05:00 | explain-equivalent-magnetic-surface-sources

- Codex for Xiaodi, local main based on 91f4cfc. Added a sentence after the surface-source formula in docs/project_summary_sections/05_exterior.tex identifying the tangential electric field jump and the normal magnetic flux jump. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T02:48:22-05:00 | expand-sphere-quadrature-derivation

- Codex for Xiaodi, local main based on 91f4cfc. Expanded the surface quadrature subsection in docs/project_summary_sections/05_exterior.tex to derive the exact spherical patch areas, show that they sum to the sphere area, and explain how the weights and retarded-time interpolation enter the discrete surface integral.
- Checked 512 weights from the implementation against the equivalent sine formula and the total area, and tested the retarded interpolation on linear data. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T02:52:20-05:00 | shorten-spherical-quadrature-presentation

- Codex for Xiaodi, local main based on 91f4cfc. Rewrote the quadrature subsection in docs/project_summary_sections/05_exterior.tex to start with the spherical parametrization and proceed directly to the patch areas and retarded sum. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T11:33:35-05:00 | document-fully-discrete-exterior-reconstruction

- Codex for Xiaodi, local main based on 91f4cfc. Applied the supplied chapter revision in docs/project_summary_sections/05_exterior.tex, corrected the azimuthal patch index to j, and added the fully discrete reconstruction. The subsection gives the time-difference stencils, retarded-time interpolation, and weighted field sums used by reconstruct_fields.
- Checked the section references and verified signs and material factors by comparing the implementation with independently differentiated retarded potentials on a small synthetic case. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T11:36:28-05:00 | shorten-discrete-reconstruction-subsection

- Codex for Xiaodi, local main based on 91f4cfc. Condensed the final subsection of docs/project_summary_sections/05_exterior.tex into a single time-difference stencil, a shared interpolation rule, and the two complete field sums. The desktop editor compiled PROJECT_SUMMARY.tex successfully.

## 2026-12-01T13:49:01-05:00 | connect-magnetic-potentials-to-lorenz-gauge

- Codex for Xiaodi, local main based on 91f4cfc. In `docs/project_summary_sections/05_exterior.tex`, stated the Lorenz gauge and the two wave equations for the equivalent magnetic sources. Linked these equations to the existing retarded surface potentials to explain their material factors.
- Compared the source with the author-provided chapter and verified that the new paragraph is the only difference. The desktop editor compiled `docs/PROJECT_SUMMARY.tex` successfully.

## 2026-12-02T01:59:55-05:00 | far-field verification in three directions

- Updated fdtd_dipole_check.run_refinement to reuse one sphere recording per grid for the primary observer and two additional directions at the same distance. Added direction_errors.csv and a two-panel E/H relative time-L2 figure.
- Ran N=90,110,130 with 48 by 48 sphere samples in src/outputs/fdtd_dipole/far_grid_90_110_130_directions. All six directional error series decreased. The maximum at N=130 was 0.377%. Verified the figure and compared the primary CSV values to the original metric. A separate two-grid check observed two FDTD runs for six reconstructions.

## 2026-12-02T16:24:03-05:00 | optional Gaussian smoothing of variable permittivity

- Codex for Xiaodi, local main based on 91f4cfc. Added a physical smoothing width (default zero) in src/fdtd/fdtd_3d.py. Smooth the native Yee samples of the complete material contrast, with zero exterior contrast. src/fdtd/err_analysis.py uses the selected material for both timestep checks and solving. src/fdtd/nonuniform_sphere_convergence.py and src/fdtd/field_extraction.py include the finite filter stencil in sphere placement.
- Verified a variable-permittivity ellipsoid against an explicit normalized 3D Gaussian sum, one Yee/PML step, speed bounds and three-mesh extraction clearance. Of 17 existing tests across material functions, automatic grid sizing and nonuniform studies, one test failed in two parameter cases on its 50-step timing margin. Reproduced the same failures with the original err_analysis.py from HEAD. No production FDTD experiment run.

## 2026-12-02T19:52:34-05:00 | dipole-field-potential-order

- Codex for Xiaodi, local main based on 91f4cfc. In src/fdtd/analytic_dipole_check.py, express the exact electric field as minus_dt_A + minus_grad_phi using the same dot products as the active report. Updated the potential ordering in the report's 05_exterior.tex and 06_verification.tex, and corrected the displacement-current sign in the former.
- Desktop report compilation succeeded. Eight analytic dipole tests passed. Compared with the previous double-cross formula in unit and nonunit media at near, far and axial points.

## 2026-12-02T21:18:27-05:00 | restore-dipole-check-import

- Codex for Xiaodi on local main at 91f4cfc. Removed the unused import of epsilon from a test module in src/fdtd/analytic_dipole_check.py. The working copy already used the double-cross electric field formula.
- Verified with the sci interpreter that fdtd_dipole_check imports, evaluates the far-point reference and plans a 128-cells-per-axis grid. All eight analytic dipole tests passed. Full FDTD refinement was not run.

## 2026-12-03T00:12:01-05:00 | dipole-refinement-figure-titles

- Codex for Xiaodi on local main. Updated the two refinement titles in src/fdtd/fdtd_dipole_check.py and added an optional point-total switch to src/fdtd/figure_style.py. Regenerated refinement and direction_errors PDF/PNG figures from the saved NPZ and CSV in src/outputs/fdtd_dipole/far_grid_refinement.
- Updated the report copies in readings/comp_elemag_final_project/project_summary_assets and the pulse caption in its project_summary_sections/06_verification.tex in the course workspace. Checked both PDF headings and sampling subtitles and compiled the report.

## 2026-12-03T00:18:27-05:00 | label-dipole-benchmark-medium

- Codex for Xiaodi on local main. Updated src/fdtd/fdtd_dipole_check.py to show the recorded homogeneous material coefficients on both refinement figures and the recorded observation point on the pulse figure. Regenerated the PDFs and PNGs from the saved sweep and updated the two report graphics. Checked the PDF labels and compiled the report.

## 2026-12-03T01:45:59-05:00 | nonuniform-exterior-grid-comparison

- Codex for Xiaodi on local main at 91f4cfc. Added an exterior option to the existing locally modified src/fdtd/nonuniform_sphere_convergence.py, reusing fdtd_3d material selection, the shared grid plan and retarded surface reconstruction. Documented the entry point in docs/PROJECT_STATUS.md.
- Ran three reduced grids (36, 44 and 48 cells per axis) with Gaussian width 0.025, exported the traces and plot, and independently reproduced all 12 adjacent-grid relative differences from those traces. Six existing nonuniform sphere tests passed. Production-resolution results have not been generated for this option.

## 2026-12-03T01:48:44-05:00 | sphere-only refinement controls

- Codex for Xiaodi on local main at 91f4cfc. In src/fdtd/nonuniform_sphere_convergence.py, added angular-grid and mesh-ratio CLI controls, separated smoothed sphere outputs by physical Gaussian width and saved the actual width and angular counts in each NPZ. Updated docs/PROJECT_STATUS.md.
- Verified sphere-only recording, plot, CSV and saved metadata on reduced 36, 44 and 48 grids using sigma 0.025 and 6 by 12 angular samples. Six existing sphere convergence tests passed. No production-resolution run.

## 2026-12-03T10:37:34-05:00 | Material parameters in sphere convergence plots

- Labeled the sampled Yee-grid permittivity extrema and Gaussian width above the plots. Regenerated the sigma 0.02 figures from saved sphere fields and checked the recomputed convergence table against the original CSV.
- Fixed the sharp-interface unit test fixture to use its own Gaussian width. All six nonuniform sphere convergence tests passed.

## 2026-12-03T10:44:12-05:00 | 3D Gaussian material comparison

- Codex for Xiaodi, local main 2f7c2b2. Added src/fdtd/plot_gaussian_epsilon.py for matched cutaways before and after applying fdtd_3d.smoothed_epsilon on an Ex grid. The current fdtd_3d.py width was observed to change to 0.1 independently during this task.
- Generated and inspected local plots in src/outputs/gaussian_epsilon for 160 cells per axis and physical widths 0.02 and 0.1. Checked exact equality at width zero and agreement within 4.5e-16 with separately constructed discrete Gaussian weights at width 0.02. No time stepping was required.

## 2026-12-03T11:48:48-05:00 | Exact-reference dipole convergence orders

- Codex for Xiaodi on local main at 2f7c2b2. Added per-observer E/H log-log fits of far-field time-L2 errors against actual mesh spacings in src/fdtd/fdtd_dipole_check.py. Saved the fitted orders in the direction plot and direction_orders.csv.
- Replotted the saved 128/208/288 sweep, checked all six slopes with the independent covariance formula, and exercised the real 24/32/40-cell sweep in a temporary directory. Added a known-power regression in src/tests/test_fdtd_dipole_check.py and set the in-box probe tests' recording duration to 2.5 to cover their required window. All six module tests passed.

## 2026-12-03T11:53:52-05:00 | Random observers in the dipole order check

- Codex for Xiaodi on local main at 2f7c2b2. Extended src/fdtd/fdtd_dipole_check.py with six uniform solid-angle observers, seed 2026, reusing each Yee run at fixed distance. Prescribed and random observers have separate figures and tables. Added a reproducibility check in src/tests/test_fdtd_dipole_check.py.
- Ran 90, 110 and 130 cells per axis with 48 by 48 angular samples. Verified all observer positions and 12 random fitted orders from the saved CSVs under src/outputs/fdtd_dipole/far_grid_90_110_130_directions/random_seed2026_n6. Five directions showed decreasing errors for both fields; the direction 3.74 degrees from the negative dipole axis had fitted orders -0.08 and -0.77. All seven dipole tests passed. The 128/208/288 sweep was not rerun.

## 2026-12-03 | Near-axis dipole angular refinement at fixed N=130

- Codex for Xiaodi, local main at 2f7c2b2. Recorded 48 by 48 and 96 by 96 angular grids in the same 242-step N=130 dipole solve and reconstructed the third seed-2026 observer over the original 243 observation times. The baseline reproduced the previous CSV. Relative time-L2 errors decreased from 0.68403% to 0.32394% for E and from 0.62398% to 0.24847% for H. Checked both norms independently from the waveforms.
- Local results and observer traces: src/outputs/fdtd_dipole/far_grid_90_110_130_directions/random_seed2026_n6/near_axis_N130/. The experiment addresses angular sensitivity on one Yee grid.

## 2026-12-03T13:44:03-05:00 | Started requested 96 by 96 dipole sweep

- Codex for Xiaodi on local main 2f7c2b2. Set REFINEMENT_N_THETA and REFINEMENT_N_PHI to 96 in src/fdtd/fdtd_dipole_check.py and started its normal entry point, retaining the phase-planned grids and nine observation directions. Archived the completed 48 by 48 outputs under src/outputs/fdtd_dipole/far_grid_refinement/sampling_48x48_20261203_134403 before rerunning.
- Current run log: src/outputs/fdtd_dipole/far_grid_refinement/run_96x96_20261203.log. Completion and output checks pending.

## 2026-12-03T14:21:18-05:00 | Completed requested 96 by 96 dipole sweep

- Codex for Xiaodi, local main 2f7c2b2. The original fdtd_dipole_check.py entry point completed 128/208/288-cell grids and all nine directions with 96 by 96 sphere samples. Started at 13:44 and finished at about 14:21. Current results reside in src/outputs/fdtd_dipole/far_grid_refinement; the earlier 48 by 48 run remains in sampling_48x48_20261203_134403.
- Verified sampling/count metadata in all three NPZs, independently recomputed primary-observer time-L2 errors, checked all 18 fitted slopes by covariance, and checked all observer radii and CSV grid counts. Near-axis errors in percent were E=0.34726/0.18049/0.18414 and H=0.28475/0.16635/0.15892, with fitted orders 0.8263 and 0.7493. Other fitted orders ranged from 1.792 to 2.027. Near-axis E is not monotone on the last two meshes.

## 2026-12-03T15:50:17-05:00 | Numbered directions for the dipole report

- Codex for Xiaodi on local main 2f7c2b2. Extended src/fdtd/fdtd_dipole_check.py to export an all_directions comparison with numbered unit-vector labels, full-precision direction CSV, and a bordered LaTeX direction table. Existing prescribed and random output groups continue to be generated.
- Regenerated the unified 96 by 96 comparison from the completed 128/208/288 sweep and checked all nine coordinates and 18 fitted orders against those saved outputs. Verified the normal entry point on temporary 24/32/40-cell grids, visually inspected the figure, compiled the LaTeX table, and passed all seven existing dipole tests. Production FDTD was not rerun for this presentation change.

## 2026-12-03T16:04:00-05:00 | Chapter 6 and unit-direction plot presentation

- Codex for Xiaodi on local main 2f7c2b2. Updated ../readings/comp_elemag_final_project/project_summary_sections/06_verification.tex with nine unit directions, the completed 96 by 96 setup, the observation window, fitted-order definition, data-checked direction/order table, and near-axis angular sensitivity. Replaced the two chapter figure assets and copied the supporting 96 by 96 CSVs into that report's project_summary_assets/data.
- Changed src/fdtd/fdtd_dipole_check.py direction plots to actual spacing h=2/N (coarse to fine left to right) and normalized numeric direction labels. Regenerated the completed-run plots, confirmed their fitted orders, and checked the normal entry point on reduced grids. An independently saved version of the script during this task removed the all-direction exporter and set the next sweep to 128 by 128; restored the requested all-direction plot group and retained that sampling setting. Authorship of the concurrent save is unverified.
- Compiled the report to ../readings/comp_elemag_final_project/PROJECT_SUMMARY.pdf with resolved cross-references and visually inspected Chapter 6 pages. The installed TeX lacks caption.sty, so a temporary CTAN caption package under /private/tmp was used for this build. A pre-existing 2.4pt overfull line in Chapter 2 remains.

## 2026-12-03T16:55:00-05:00 | Synchronized latest 128 by 128 observer results

- Codex for Xiaodi on local main 2f7c2b2. Verified the prescribed and random direction outputs saved at 16:43 both contain the latest 128 by 128 sweep. The all_directions group was stale at 96 by 96. Archived that combined group and regenerated it from the current CSVs, checking all 18 slopes.
- Updated ../readings/comp_elemag_final_project/project_summary_sections/06_verification.tex and its two figure assets and supporting CSVs for the latest run. All 18 observer errors decrease. Near-axis fitted orders are 1.1092 and 0.6720; the finest-grid relative errors are 0.1010% and 0.09620%.
- The open document compiled successfully using the desktop editor compiler. Checked every table order against the saved CSV and visually inspected the combined plot. No FDTD rerun.

## 2026-12-03 | Default dipole plot now includes every observer

- Codex for Xiaodi on local main 2f7c2b2. Changed src/fdtd/fdtd_dipole_check.py so direction_errors.pdf and its CSVs at the output root contain all observers. Prescribed directions retain their own subgroup, random directions retain theirs, and all_directions remains a matching copy for existing links. The normal entry prints the combined figure path.
- Updated the current saved outputs to that layout, preserving the previous root three-direction outputs in prescribed_directions. A real reduced 24/32/40-cell sweep verified 27 combined error rows, nine prescribed rows, 18 random rows, identical root/all_directions PDFs, and the final path message.

## 2026-12-03 | Restored N on the dipole convergence axes

- Codex for Xiaodi changed src/fdtd/fdtd_dipole_check.py to plot direction errors against the number of cells per axis N, retaining normalized numeric direction labels and fitting orders against h. Regenerated the saved 128 by 128 figures and verified unchanged fitted orders.
- Synchronized the direction figure and its caption in ../readings/comp_elemag_final_project/project_summary_sections/06_verification.tex. The desktop editor compiled the updated document successfully.

## 2026-12-03 | Dipole direction angles in Table 2

- Codex for Xiaodi added the angle to p0=(1,-1,1), in degrees, to Table 2 in ../readings/comp_elemag_final_project/project_summary_sections/06_verification.tex. Computed angles from the full-precision saved unit vectors. The near-axis sixth direction is 176.3 degrees from p0, consistent with 3.7 degrees from its negative.
- The edited document compiled successfully with the desktop editor compiler.

## 2026-12-03 | Formulation paragraph on the finite FDTD box

- Codex for Xiaodi updated the closing paragraph of ../readings/comp_elemag_final_project/project_summary_sections/01_model.tex to identify the FDTD box [-1,1]^3, the PML inside its outer boundary, and exterior reconstruction from the enclosing sampling sphere. Existing references to Sections 3 and 5 are used.
- The updated project compiled successfully with the desktop editor compiler.

## 2026-12-03T18:58:09-05:00 | Authorized latest-file publication

- Changed by Codex for Xiaodi on local main, starting commit 2f7c2b2. Xiaodi explicitly requested pushing all latest files while preserving the running computation. Observed PID 20910 running fdtd_dipole_check.py before publication.
- Included current source edits in src/fdtd/fdtd_3d.py, src/fdtd/fdtd_dipole_check.py, src/fdtd/field_extraction.py, src/fdtd/nonuniform_sphere_convergence.py, and src/fdtd/plot_gaussian_epsilon.py, with src/tests/test_fdtd_dipole_check.py and src/tests/test_nonuniform_sphere_convergence.py. The current dielectric parameters are epsilon=1.5, Gaussian width 0.025, and extraction angular grid 48 by 48; authorship of independent parameter edits is unverified.
- Synchronized the latest report from ../readings/comp_elemag_final_project into docs/PROJECT_SUMMARY.tex, docs/PROJECT_SUMMARY_README.md, docs/project_summary_sections/, and docs/project_summary_assets/. Updated docs/PROJECT_STATUS.md and docs/TIMELINE.md. The explicit publication request covers these formerly ignored report paths; repository ignore/governance files are unchanged. Raw src/outputs/ data retain their existing ignore treatment.
- Fetched origin and confirmed local and remote main agree before committing. Reviewed diffs, syntax-checked seven changed Python files, checked newly included report file sizes and credential-like content, and compiled the active report successfully. Prior task entries record numerical regressions; no new production solve was launched for publication.
- The editable report is published with its figures and CSV evidence. The stale locally exported report PDF is omitted. The running 128/256/384-cell sweep has no completed N384 output at this observation.
- Publication-copy cleanup removed inherited trailing whitespace in the copied TeX sections only. The active report sources and running solver files were not rewritten for that cleanup.

## 2026-12-03 | Verified publication and active simulation

- GitHub accepted main update 2f7c2b2..a15593c, covering 59 changed files and the current editable report. The working tree was clean after that push.
- Verified the same fdtd_dipole_check.py process, PID 20910, remains active after publication. Updated docs/PROJECT_STATUS.md to record the published code/report snapshot.

## 2026-12-03 | Reusable saved dipole sphere histories

- Codex for Xiaodi added compressed, atomic per-grid sphere archives in src/fdtd/fdtd_dipole_check.py, saved after solving and before observer reconstruction. Archives contain the complete surface dictionary and source, medium, PML, and grid parameters. Added safe loading and --surface-files/--output-dir replay through the normal nine-observer analysis.
- Exact far-field references now use source and medium metadata from the surface record, so editing current source parameters does not change the reference for archived fields. Existing processes retain their loaded code and will not gain the new save step.
- Added the archived-source regression in src/tests/test_fdtd_dipole_check.py. All eight tests passed. A separate reduced 24/32/40-cell sweep saved three archives; CLI replay reproduced all three output error/order CSVs without invoking an FDTD solve. Updated docs/PROJECT_STATUS.md. No production sphere histories have been generated by this change.

## 2026-12-03 | Authorized sphere archive update 1203

- Xiaodi requested pushing the reusable sphere-history implementation with 1203 at the end of the commit message. Codex reviewed the four changed files, checked Python syntax and whitespace, and fetched origin before staging.
- Files are src/fdtd/fdtd_dipole_check.py, src/tests/test_fdtd_dipole_check.py, docs/PROJECT_STATUS.md, and docs/TIMELINE.md. The preceding entry records eight passing tests and CLI replay verification.
- PID 20910 was still running the original dipole computation during publication preparation. No restart, signal, checkout, or solver-parameter change is part of this push.

## 2026-12-03 | Concise Gaussian material-assignment derivation

- Codex for Xiaodi revised the Material assignment subsection in ../readings/comp_elemag_final_project/project_summary_sections/03_fdtd.tex and synchronized docs/project_summary_sections/03_fdtd.tex. The raw piecewise-smooth sampling, continuous Gaussian average, normalized separable stencil, one-time native-grid filtering, physical-width convention, small-width limit, and homogeneous exterior/PML clearance now match fdtd_3d.py.
- Verified the three-dimensional product weights against scipy.ndimage.gaussian_filter on a piecewise-smooth irregular inclusion, including zero padding. The active report compiled successfully with the desktop editor compiler. Solver source and the running simulation were not modified for this document edit.

## 2026-12-03T20:30:58-05:00 | observer-distance-replay-start

- Changed and recorded by Codex for Xiaodi on local main, base 1b3f8b5. Xiaodi requested observers at multiple distances and angles using the saved sphere records. Existing edits to docs/project_summary_sections/03_fdtd.tex and docs/TIMELINE.md belong to the preceding Gaussian derivation entry and are preserved.
- Added src/fdtd/dipole_observer_sweep.py and updated docs/PROJECT_STATUS.md. Default observers use four source-centered distances (0.45, 1, 5, 100*sqrt(3)) and the existing nine directions. The script calls the existing full surface integral and saved-source exact reference; it never calls the solver. Observation histories and exact references are saved separately from the original sphere archives.
- Verified Python syntax and whitespace, then started production replay from the completed N128/N256/N384, 128-by-128 sphere archives. Initial N128 near-point comparisons have completed; full results remain pending. Remote fetch failed because github.com could not be resolved; no publication is requested or attempted.
- Next: complete replay, check the far-distance results against the existing output, independently recompute norms/orders, and inspect the exported figures.

## 2026-12-03T20:35:43-05:00 | observer-distance-replay-verified

- Changed and recorded by Codex for Xiaodi on local main, base 1b3f8b5. Completed src/fdtd/dipole_observer_sweep.py and added src/tests/test_dipole_observer_sweep.py; updated docs/PROJECT_STATUS.md and docs/TIMELINE.md. The preceding material-assignment edits remain untouched.
- Reused the three production sphere archives to evaluate 36 source-centered observers on each of N128, N256, and N384. Distances are 0.45, 1, 5, and 100*sqrt(3); directions are the existing three prescribed and six seed-2026 directions. Saved full reconstructed/exact observer waveforms, error/order CSVs, verification.json, and MATLAB-style boxed PNG/PDF figures under src/outputs/fdtd_dipole/observer_distance_sweep/. No FDTD solve was started.
- The regression uses exact sphere fields for an off-center, non-default dipole and reconstructs two directions at distances 0.45 and 8. It verifies the common relative-time window, actual observer geometry, full-field accuracy, independent trapezoidal norms, rejection of interior points, and absence of solver calls. It passed with 64-by-128 angular samples; an exploratory 32-by-64 check had a 0.56-percent maximum error, above the chosen 0.5-percent bound.
- Independently recomputed all 216 production E/H norms and all 72 fitted slopes, and reproduced all 27 existing far-observer E/H pairs within roundoff. Verified finite histories, source-centered distances, and common relative observation windows. Visually inspected convergence.png and distance_errors.png; no clipped labels or legends. At N384 and distance 0.45, E/H errors range approximately 0.03--0.05 percent.
- Limitations: five field/distance comparisons in near-axis direction 6 are nonmonotone between N256 and N384. Fixed sphere quadrature and FDTD errors are not separated by this experiment; no universal second-order claim is made. Original archives, original far-field outputs, report sections, and solver files were not modified. This work is local only; remote DNS was unavailable and no push was requested.
- Final CLI check: --plot-only redrew both figures and regenerated the tables from saved observer waveforms with exit code 0. git diff --check passed. The output README documents the record window, exact-field denominators, replay parameters, and nonmonotone cases.

## 2026-12-03T21:15:02-05:00 | standalone-observer-plotting

- Changed and recorded by Codex for Xiaodi on local main, base 1b3f8b5. At the user request, moved the unchanged plot_results function from src/fdtd/dipole_observer_sweep.py into src/fdtd/plot_dipole_observer_sweep.py. The sweep imports that function, so both entry points share one plotting implementation.
- The standalone entry reads only metadata and relative errors from saved observers_N*.npz, exports the same two PNG/PDF figure pairs, and imports no solver or reconstruction modules. DATA_DIR and CLI input/output directories are editable. Updated docs/PROJECT_STATUS.md and the output README; original field archives and unrelated report edits remain untouched.
- Verification: the standalone CLI completed with exit code 0 and regenerated all four figure files. Syntax and whitespace checks passed. A loader smoke check verified grid order 128/256/384, error shapes (4,9,2), and that neither fdtd_3d nor near-to-far-field is imported.

## 2026-12-03T21:31:51-05:00 | pulse-errors-at-multiple-distances

- Changed and recorded by Codex for Xiaodi on local main, base 1b3f8b5. Extended src/fdtd/plot_dipole_observer_sweep.py to draw a separate E/H pulse-and-tail figure for every distance at selected directions. Default PULSE_DIRECTIONS=(0,) fixes the (1,1,1) direction; None selects every saved direction. TAIL_DELAY=0.05 remains editable.
- Each observer uses its own exact-field peak, sampled on the finest saved time grid, with that same denominator used for all N. E and H have separate peaks. The upper time coordinate is t-d/c and the lower is t-d/c-Ts. Saved normalization.csv exposes the four pairs of denominators. Added an optional history-loading flag while preserving the lightweight summary loader.
- Verification: the standalone CLI completed, and the final pulse renderer generated all four PNG/PDF pairs from existing observer waveforms. Independently checked every recorded peak against the finest exact reference and checked finite nonnegative normalized errors for all three meshes. Inspected the near-distance figure for clipping. No solver or surface reconstruction module is imported; no numerical histories or report sections were changed.

## 2026-12-03T21:58:04-05:00 | chapter-six-multiple-observer-verification

- Changed and recorded by Codex for Xiaodi on local main, base 1b3f8b5. User requested revising Chapter 6 for multiple distances and directions, then explicitly requested p estimates. Updated ../readings/comp_elemag_final_project/project_summary_sections/06_verification.tex and its docs/project_summary_sections/06_verification.tex mirror. Existing Gaussian material-assignment and standalone plotting edits are preserved.
- The chapter now uses N128/N256/N384, four distances, and nine common unit directions. Retained the homogeneous dipole reference and its Chapter 5 cross-references; verified Kort-Kamp and Farina page 113, equations 19--20, against ../readings/2011_farina_1.pdf. Defined both relative time-L2 and pointwise peak-normalized errors, including shared finest-time-grid exact peaks. Replaced obsolete monotonic-convergence claims.
- Added all 72 measured p_E/p_H estimates in a bordered distance-by-direction table. Five nonmonotone field/distance cases are marked. The table was independently compared with orders.csv after rounding. Fits use all three actual h values, not a two-grid doubling assumption.
- Added the compact closest/farthest convergence export to src/fdtd/plot_dipole_observer_sweep.py and made distance summaries fit report width. Three unique observer_*.pdf figures and data/dipole_observer_{errors,orders,peak_normalization}.csv were copied into both active and mirrored project_summary_assets trees. Full observer records remain unchanged. Restored only the missing label 1.1 on the existing permittivity equation in both 01_model.tex files so the pre-existing Chapter 3 reference resolves; no model wording or formula was changed.
- Verification: desktop editor compilation passed. Local PDF compilation initially lacked caption.sty; reused the existing /private/tmp/chapter6_caption/caption package through a process-local TEXINPUTS, without installing or changing system packages. Final two-pass compilation produced the existing active PROJECT_SUMMARY.pdf, with no undefined references or citations. Rendered and visually inspected Chapter 6 pages 12--16; all three figures precede Chapter 7, with legible tables and no Chapter 6 overflow. The pre-existing 2.4-point spectrum-figure overflow in Chapter 2 remains unchanged. Codex UI automation was unavailable; verification used the dedicated compiler and local PDF rendering instead.
- Updated docs/PROJECT_STATUS.md and docs/TIMELINE.md. Supporting assets are local and retain existing Git ignore treatment; no publication or FDTD solve was performed.

## 2026-12-03T22:49:05-05:00 | clearer-multidistance-results-explanation

- Codex for Xiaodi clarified the two results subsections in the active 06_verification.tex and its docs mirror: purpose of finite-distance observers, interpretation of p near two, fixed-observer convergence curves, observer-specific relative norms, limits of nonmonotone slopes, fixed exact peaks across meshes, arrival-relative time, and tail residuals. Preserved all 72 order estimates and measured error ranges.
- Matched the user-selected convergence.pdf to its actual four-distance layout and corrected its caption. Copied that existing plot under its original output name into both report asset folders. No solver, observer waveforms, or numerical results were changed.
- Verification: saved Chapter 6 compiled successfully with the built-in editor compiler. The four-distance figure caption matches the selected output file. No separate PDF was compiled or exported.

## 2026-12-04T12:22:21-05:00 | cpml-implementation-start

- Codex for Xiaodi inspected the existing Jin auxiliary B/D PML, the user-supplied yee_fdtd.pdf Section 6.3, and the active solver/callback/material contracts. User authorized retaining the existing PML and adding CPML as the default absorber. The NumPy-only Yee solver and native staggered grids remain the baseline.
- Observed pre-existing parameter edits: fdtd_3d.EPSILON_SMOOTHING_SIGMA=0.01, fdtd_dipole_check refinement offsets=(0,128,384), and plot_gaussian_epsilon display cells=90. Authorship is not established; these edits and all report/observer changes are preserved. Branch main, base 1b3f8b5. Remote fetch failed because github.com could not resolve; no publication is requested. Process listing was unavailable; no running process is restarted or signaled.
- Plan: add selectable CPML with layer-only derivative memories and nonmutating H-output prediction, expose settings, record boundary metadata, and validate against the retained solver and a larger-domain reference before reporting measured results.

## 2026-12-04T12:35:38-05:00 | cpml-implementation-verified

- Changed and recorded by Codex for Xiaodi on local main, base 1b3f8b5. Added NumPy-only src/fdtd/cpml.py and selectable CPML integration in src/fdtd/yee_solver.py; retained the existing Jin PML functions and branch. Default absorber is cpml when pml_cells>0; pml_cells=0 retains PEC. CPML stores only derivative-axis slabs and uses nonmutating H prediction for aligned output.
- Added editable PML_TYPE/CPML_KAPPA_MAX/CPML_ALPHA_MAX settings in src/fdtd/fdtd_3d.py and src/fdtd/fdtd_dipole_check.py, and propagated the choice in src/fdtd/err_analysis.py. Recorded boundary metadata in dipole, near-to-far, and nonuniform sphere histories (src/fdtd/near-to-far-field.py and src/fdtd/nonuniform_sphere_convergence.py). Dipole loading identifies pre-CPML archives as legacy PML; replay in fdtd_dipole_check.py and src/fdtd/dipole_observer_sweep.py rejects mixed methods/CPML parameters before reconstruction. Updated src/fdtd/run_metrics.py to count layer-memory work rather than applying the old B/D-PML estimate to CPML.
- Added src/tests/test_cpml.py covering exact convolution, zero-loss equivalence, callback independence, matched material/time scaling, physical-interior Gauss laws, archive validation, and a larger-domain reflection reference. All 74 suite tests passed in 37.074 s. Independent legacy regression on a rectangular nonunit-medium grid gave bitwise-identical E/H/charge to a solver snapshot saved before implementation. Package and direct-module imports were checked.
- The first suite run exposed two old assertions in src/tests/test_nonuniform_analysis.py requiring a 50-step reference reserve. Both failures were reproduced with the pre-change solver. Existing simulation_time already used 20 steps; aligned that test and err_analysis.py comments with the existing 20-step window without changing the physical simulation times. The final suite passes.
- The matched-domain test used h=.05, dt=2.5/140, T=2.5, 40^3 small cells with 8 absorbing cells per wall, and a 90^3 PEC reference at the same spacing. Three probes lie inside the shared physical interior. Peak-normalized E errors: PEC 0.2596063430, legacy PML 0.0002245011, CPML 0.0006675686 (fractions). The default CPML is not more accurate than legacy PML in this test; no universal superiority is claimed. Saved measured summary/test logs in src/outputs/cpml_validation/.
- Added docs/CPML.md and a root README.md pointer; updated docs/PROJECT_STATUS.md and docs/TIMELINE.md. Earlier parameter/report/observer edits were preserved. No production run was started, existing histories were not relabeled or overwritten, and no report claims were changed to CPML. Remote DNS remained unavailable; no push was requested or performed.

## 2026-12-04T12:39:22-05:00 | absorber-log-labels

- Codex for Xiaodi inspected the user's report that FDTD still prints PML on local main, base 1b3f8b5. Several startup/summary messages were hard-coded; solver selection already used the selected method. Existing unrelated report, observer, and parameter changes were preserved. Remote access remained unavailable from the preceding task; no publication was requested.
- Updated src/fdtd/fdtd_3d.py, src/fdtd/fdtd_dipole_check.py, and src/fdtd/nonuniform_sphere_convergence.py to label layer counts, thickness, initialization, and summaries using CPML/PML (PEC when disabled). The dipole grid planner now receives the dipole script's method for consistent logging. No field-update equations or simulation parameters changed.
- Verification: all five test_auto_grid.py tests passed; captured automatic-grid output for both method selections and confirmed CPML/PML labels; parsed all three edited Python files successfully. No production solve was rerun or interrupted. Already-running Python processes retain their previously loaded code.

## 2026-12-04T12:47:12-05:00 | selectable-absorber-plot-labels

- Codex for Xiaodi on local main, base 1b3f8b5, followed up on the request that plots support both PML and CPML. Inspected existing exports and saved-data readers; preserved the unrelated working-tree changes already recorded above. Remote access remained unavailable from the preceding implementation task; nothing was published.
- Added saved-metadata boundary_label in src/fdtd/figure_style.py. Updated src/fdtd/plot_fields.py field PNG/GIF titles and reference/dipole/exterior plots, src/fdtd/err_analysis.py argument forwarding, src/fdtd/fdtd_dipole_check.py refinement titles, and src/fdtd/nonuniform_sphere_convergence.py sphere/exterior labels and exterior archive metadata. Updated src/fdtd/near-to-far-field.py to preserve boundary metadata through reconstruction and allow PML/CPML selection for the illustrative sphere drawing.
- Updated src/fdtd/plot_dipole_observer_sweep.py to retain saved method metadata, recognize pre-CPML observer archives as legacy PML, filter via --pml-type, and reject mixed-method refinement sets. src/fdtd/dipole_observer_sweep.py now uses that same reader for --plot-only. Added usage notes in docs/CPML.md and updated docs/PROJECT_STATUS.md; this entry records docs/TIMELINE.md itself.
- Verification: eight nonuniform-analysis tests passed; the full 74-test suite passed (log /private/tmp/cpml_plot_tests.log). Small real 12^3 solves generated native E/H plots for both PML and CPML under /private/tmp/cpml_plot_check; inspected both E images and verified their titles. Also rendered both methods' reference-error plots, checked old-archive inference, method filtering, rejection of mixed files, and parsed all eight edited Python files. git diff --check passed.
- Only plot metadata, labels, and replay selection changed; field-update equations and production run parameters were preserved. Existing production figures and histories were not overwritten, no production solve was started or interrupted, and no report edits or publication were made. New figures follow the method recorded in their data.

## 2026-12-04T18:43:00-05:00 | nonuniform sphere smoothing experiment

- Codex for Xiaodi, local main at base 1b3f8b5. Added optional extraction radius and output directory in src/fdtd/nonuniform_sphere_convergence.py. Recorded the matched sharp and Gaussian-smoothed sphere experiment and its command in docs/PROJECT_STATUS.md.
- Recomputed all four rows of the convergence table from the three archived CPML sphere histories in sigma_0.01 and checked them against convergence.csv. Regenerated and visually inspected the two plots under src/outputs/nonuniform_sphere_convergence/paired_cpml/smooth_figures/.
- The sharp control passed the geometry and material checks. Its three meshes, CPML type, time grid, sphere nodes, normals and weights match the smooth archives. Six nonuniform sphere convergence tests passed. Only the configuration was evaluated for the sharp case.

## 2026-12-04T19:08:00-05:00 | five-distance dipole refinement

- Codex for Xiaodi on local main at 1b3f8b5. Added three intermediate levels to the proposed four-grid dipole refinement. The current base gives N=128,144,160,184,208,232,256, with nine directions at distances 0.5,1,5,10,100 and a fixed 128 by 128 angular grid.
- Updated src/fdtd/fdtd_dipole_check.py, src/fdtd/dipole_observer_sweep.py and src/fdtd/plot_dipole_observer_sweep.py. A normal dipole run records each surface once, computes all 45 observer histories, fits an order per field and observer, and saves tables and figures in a new method-specific directory. The same CLI accepts saved surfaces for replay.
- Updated docs/PROJECT_STATUS.md and added the planned experiment to docs/project_summary_sections/06_verification.tex and its active copy under readings/comp_elemag_final_project. The active report compiled in a temporary directory with resolved references. Existing measured figures and tables remain associated with their original runs.
- Verified automatic base N=128. A reduced seven-grid CPML end-to-end run (N=24 to 36, angular grid 8 by 16) checked all 315 grid-observer comparisons and 90 slopes. Replaying its saved surfaces reproduced both CSVs byte-for-byte. Inspected the five-distance convergence plot and checked the five pulse figures. No production FDTD run was started. Integration outputs: /private/tmp/dipole_seven_five_cr_c2_g0.
- The full suite passed 70 of 74 tests. Four failures were in the separate nonuniform-sphere tests, whose hard-coded expectations use ratio 1.25 while the current nonuniform setup uses 1.05. All six nonuniform-sphere tests passed with their original ratio set in memory. A remote dry-run fetch was unavailable due to DNS; no publication was requested.

## 2026-12-04T20:13:00-05:00 | dielectric face

- Codex for Xiaodi, local main at faebe56. The working tree already contained changes to fdtd_3d.py, freq.py and fdtd_dipole_check.py. The configured material permittivity was 100, the sphere radius was 0.3 and the Gaussian width was 0.01.
- Added the ghost_face material to src/fdtd/fdtd_3d.py, retaining the solid ball as the sphere option. Eye and mouth openings span the ball along y. Updated src/fdtd/plot_gaussian_epsilon.py to show the front section of both 3D Ex-grid volumes and save face previews in their own directory. Updated docs/PROJECT_STATUS.md with the material setting needed for the historical solid-sphere experiment.
- Verified the eye, wink, mouth and tongue at several depths and after translating and scaling the head. Checked raw and smoothed values on all three electric Yee grids, the uniform background, the zero-width limit and the solid-sphere option. Four material tests and five grid-planning tests passed. Generated and inspected src/outputs/gaussian_epsilon/ghost_face/sigma_0.01/epsilon_N176.png and its companion PDF. No production field solve was run.

## 2026-12-04T20:24:00-05:00 | discover saved dipole surfaces for replay

- Codex for Xiaodi on local main at faebe56. Existing working-tree settings in `src/fdtd/freq.py` (1% retained energy and 10-degree tolerance) yielded a different base grid than the saved runs. The replay CLI also looked only in the boundary-specific output directory.
- Updated `src/fdtd/dipole_observer_sweep.py` to discover completed archives in the boundary-specific study or the older refinement directory. Updated `docs/PROJECT_STATUS.md` and added a CLI regression in `src/tests/test_dipole_observer_sweep.py`. The separate simulation entry point still plans new grids.
- Both observer unit tests passed. The new default found the eight CPML archives from N=128 through 272. Replayed one actual N=128 observer at distance 0.5 along (1,1,1), obtaining relative time-L2 errors of 0.2456% in E and 0.2287% in H. A temporary two-grid run through the no-argument CLI produced eight PDFs and reproduced the saved E/H errors for all 45 observers on both test grids. The full eight-grid sweep was not run.

## 2026-12-04T20:46:00-05:00 | dipole angular sampling

- Codex for Xiaodi on local main at faebe56. Added `--angular-study` to `src/fdtd/fdtd_dipole_check.py`. Each mesh records three independent quadratures of the same Yee field in one solve. The native trilinear stencils in `src/fdtd/field_extraction.py` are reused at every time step.
- `src/fdtd/dipole_angular_comparison.py` reconstructs the finest mesh at the distances and directions used by `src/fdtd/dipole_observer_sweep.py`, saving field histories, error ratios and one figure. Updated `src/README.md`, `docs/PROJECT_STATUS.md` and this timeline.
- Added `src/tests/test_dipole_surface_samplings.py` and `src/tests/test_dipole_angular_comparison.py`. On a two-mesh integration test the coordinator saved six archives with two solves, reproduced the finest-mesh output after resuming, and rejected a different source configuration.
- Started the eight-grid CPML run in `src/outputs/fdtd_dipole/dipole_angular_sweep_cpml/`. For N=128, all three archives contain the same 239 times. The E and H histories at 128 by 128 agree exactly with the previous single-sampling run at every sample. The angular comparison at N=272 follows the remaining solves.
- On Xiaodi's request to run it personally, stopped the production process during N=208. N=128,144,160,184 have 12 complete archives. Running the file directly now resumes the angular study; `--spatial-study` selects the prior single-angular-grid workflow. Thirty dipole tests passed.

## 2026-12-04T22:59:00-05:00 | plot the completed dipole surface study

- Codex for Xiaodi on main at 5670da9. Found the full production study in src/outputs/fdtd_dipole/far_grid_refinement/surfaces/N*/. Verified all 24 archive CRCs, the three angular samplings, eight Yee grids, fixed dipole, sphere radius, and boundary metadata.
- Updated src/fdtd/plot_dipole_observer_sweep.py, src/fdtd/dipole_observer_sweep.py and src/fdtd/dipole_angular_comparison.py to generate the figures from this study without a boundary argument. Raw replay uses the existing exterior integral. Redrawing the figures reuses matching observer data. Figure titles omit the boundary method while comparisons check the archived settings.
- Added regression coverage in src/tests/test_dipole_observer_sweep.py and src/tests/test_dipole_angular_comparison.py. Updated src/README.md and docs/PROJECT_STATUS.md with the plotting entry point and output directory. The temporary two-grid regression covers raw surface replay, the angular and spatial plots, and regeneration after removing a figure.
- Ran the existing plot_dipole_observer_sweep.py entry point with no arguments and checked nine PDF/PNG pairs in far_grid_refinement/observer_plots/. Checked 360 spatial error rows, 135 angular rows and all 90 fitted E/H orders. The spatial observer waveforms and errors matched the earlier observer files exactly on all eight grids. All 32 dipole tests passed. No FDTD solve or external publication.

## 2026-12-04T23:12:00-05:00 | choose Yee grids for dipole figures

- Codex for Xiaodi on local main at 5670da9. Added SELECTED_N and --grids to src/fdtd/plot_dipole_observer_sweep.py for surface archives and observer-only sweeps. Reused fixed-sampling selection in src/fdtd/dipole_observer_sweep.py. Updated src/README.md and docs/PROJECT_STATUS.md. Default subset exports have their own directory.
- Added a regression to src/tests/test_dipole_observer_sweep.py covering the editable setting, CLI override, missing and single grids, selected fits, angular comparison at max(selected N), and preservation of the full-study figures. Ran the real plotting command for N=128,208,272, verified nine PDF/PNG pairs, 135 spatial observer rows, 90 fitted orders and the N=272 angular table against the full study. No FDTD solve was run. Reviewed the current Chapter 6 text for figure recommendations.

## 2026-12-04T23:21:00-05:00 | record three angular grids for nonuniform materials

- Codex for Xiaodi on local main at 5670da9. Updated fdtd_3d.py and nonuniform_sphere_convergence.py, added nonuniform_surface_results.py and material/surface regression coverage. Added a graded ellipsoid and a three-material study using the existing Gaussian filter and solver. Full E/H histories and sphere geometry persist per mesh and angular grid. The existing entry point supports restart and plot-only replay.
- Verified the production grid plan for all three materials and exercised real small-grid solves, all three requested angular samplings, saved-field replay, and an independent tangential difference calculation. The production solves are left for the user to launch. Updated src/README.md and docs/PROJECT_STATUS.md.

## 2026-12-04T23:39:00-05:00 | align Gaussian preview with the chosen FDTD material

- Codex for Xiaodi on local main at 5670da9. Updated plot_gaussian_epsilon.py to use the configured Ex grid and the solver's selected permittivity. Cutaway geometry comes from sampled contrast. Each nonuniform material study writes a base-mesh preview from its own material and sigma.
- Checked the current 192³ ghost-face PNG and PDF export and the small graded-ellipsoid study. Regression tests cover zero width, custom permittivity on a rectangular mesh, and elementwise equality with the Yee material sampler.

## 2026-12-04T23:45:00-05:00 | graded ellipsoid material preview

- Observed the active material selection had changed to graded_ellipsoid. Updated the preview labels with the actual grid counts and removed orientation-dependent color shading. Rendered and inspected the 192³, sigma=0.01 cutaway and verified all three preview tests.

## 2026-12-04T23:48:00-05:00 | solid dielectric torus

- Added torus to the shared material selector for FDTD, surface refinement and the Gaussian preview. The major and tube radii sum to the declared enclosing radius. Checked the hole, ring, exterior and translated geometry against analytical material values.

## 2026-12-04T23:55:00-05:00 | graded donut

- Renamed the ring case to donut and made its interior permittivity quadratic in distance from the circular centerline. Updated Gaussian comparison headings to Raw and After smoothing. Verified intermediate values of the radial profile, the central hole and the exterior, and ran the preview tests.

## 2026-12-04T23:58:00-05:00 | compact Gaussian comparison

- Reduced the figure and label sizes, placed the shared color scale beneath the two 3D views, and raised the donut viewing angle. Checked the regenerated PNG visually and ran all three preview tests.

## 2026-12-04T23:59:00-05:00 | current location in the material preview

- Marked the configured current center on both material cutaways and regenerated the donut PNG/PDF.

## 2026-12-05T00:20:00-05:00 | four matched Yee meshes for surface refinement

- Extended the material study to four meshes with an explicit base count. The recorder, archive replay and plots cover all adjacent pairs, with two observed orders, one common fine reference and machine-readable time curves. Three-level replay remains available.
- Verified matching mesh spacings, bounds and times for both donut plan-only runs. Exercised small four-mesh FDTD calculations, archive replay, resume and an independent tangential norm. Both triplet orders reproduce an imposed quadratic error. No production solve was launched.

## 2026-12-05T00:26:00-05:00 | one-click paired donut study

- Codex for Xiaodi, main at 5670da9. Updated src/fdtd/nonuniform_sphere_convergence.py, src/README.md and docs/PROJECT_STATUS.md to make Run select the two donut widths, a common radius and matched meshes. Existing custom command-line experiments keep their settings.
- Verified no-argument dispatch for both cases and the output location. All ten nonuniform tests passed. The existing process was left running with its original settings.

## 2026-12-05 | mark raw dielectric outlines on FDTD field slices

- Codex for Xiaodi, main at 5670da9. Updated src/fdtd/fdtd_3d.py and src/fdtd/plot_fields.py to show the raw material outline on all three signed field slices in the standard export. Checked both donut radii on the equatorial plane and ran a short 32-cubed E/H export in a temporary directory.

## 2026-12-05 | axial current for the donut experiment

- Codex for Xiaodi changed CUSTOM_DIRECTION in src/fdtd/fdtd_3d.py to (0, 0, 1). Verified the current callable supplied to the solver returns (0, 0, 0.5) at the origin at t=0.25.

## 2026-12-05T00:53:00-05:00 | parameter names on nonuniform field data

- Codex for Xiaodi on main (5670da9). Updated src/fdtd/nonuniform_sphere_convergence.py, src/tests/test_nonuniform_material_study.py and src/README.md. Surface histories, exterior traces and numerical comparison data use filenames with the configured material, permittivity parameter, smoothing width, sampling radius, current direction, absorber, duration, angular sampling and Yee mesh counts. Replay uses the saved setup and accepts existing surface filenames.
- Ten nonuniform tests passed, including a four-mesh write, mixed old/new archive replay and restart. No production data were rewritten.

## 2026-12-05 | magnetic-field magnitude in the standard donut slices

- Codex for Xiaodi added a magnetic slice quantity in src/fdtd/fdtd_3d.py and a nonnegative magnitude view in src/fdtd/plot_fields.py. Checked a known (3,-4,0) field and the normal PNG/PDF/GIF export using a 32-cubed CPML run to time 0.35 in a temporary folder.

## 2026-12-05 | electric and magnetic magnitude slices

- Codex for Xiaodi updated src/fdtd/fdtd_3d.py to select magnitude for the electric display as well. A 24-cubed run verified both plot quantities, zero-based color scales and PNG/PDF/GIF export in a temporary folder.

## 2026-12-05T01:04:00-05:00 | isolate nonuniform study configurations

- Codex for Xiaodi on main at 5670da9. The on-disk entry again used the three-material defaults and plain archive names. Restored the paired donut entry and parameter filenames in src/fdtd/nonuniform_sphere_convergence.py. Each new setup selects its own directory based on the complete manifest. Matching legacy archives can resume in place. Updated src/tests/test_nonuniform_material_study.py and src/README.md.
- Verified the actual sphere and paired donut plans against the existing output tree without starting production solves. All twelve nonuniform tests passed, including small-grid solve, archive replay, default dispatch and conflicting-setup checks.

## 2026-12-05 | use the automatic base in the paired donut entry

- Codex for Xiaodi removed the fixed 192-cell override in src/fdtd/nonuniform_sphere_convergence.py. Plan both widths with the configured FFT, material and phase settings and share the larger even count. Updated src/tests/test_nonuniform_material_study.py, src/README.md and docs/PROJECT_STATUS.md. Corrected the energy-fraction comment in src/fdtd/freq.py without changing its value.
- Both real plans produced 60, 74, 88 and 108 cells per axis and 195 time steps. Twelve nonuniform tests passed. No production solve was started.

## 2026-12-05 | editable recording time and one-click study settings

- Codex for Xiaodi updated src/fdtd/nonuniform_sphere_convergence.py, src/tests/test_nonuniform_material_study.py and src/README.md. The Run settings now expose the recording end time, optional time-step cap, material, widths, radius and mesh settings. The default duration follows fdtd_3d.T_END.
- Both production-size plans accepted a test override of T_END=3 and reported 293 frames. A four-mesh small solve through the Run entry wrote histories ending at 0.5 with a 0.01 time-step cap and a solver default of 2. All twelve nonuniform tests passed.

## 2026-12-05 | automatic sphere recording duration

- The nonuniform study now estimates the direct-pulse end from the source duration, support radius, sampling radius, and slowest speed. The Run settings allow an additional tail or a fixed end time.
- Both donut plans gave an end time of 1.9179869 and 188 frames. Thirteen nonuniform tests passed. Verification used planning and tests without a production solve.

## 2026-12-05 | stronger prescribed current for the donut experiment

- Codex for Xiaodi changed CUSTOM_AMPLITUDE from 1 to 100 in src/fdtd/fdtd_3d.py. The nonuniform study uses this source and includes its amplitude in the saved configuration.
- Checked all three current components at three spatial locations and five times against 100 times the unit-amplitude source. The source-center magnitude at t=0.25 was 50. No production solve was launched.

## 2026-12-05 | label sphere convergence orders with fitted grids

- Updated the nonuniform study plot titles to identify the three grid counts used for each order. Regenerated the two requested donut sphere_difference PDF/PNG pairs from saved metrics. Verified all eight PDF panel titles contain the expected counts and orders.

## 2026-12-05 | tangential sphere field maps

- Added src/fdtd/plot_sphere_tangential_map.py and generated the PNG/PDF tangential_map_N88_N108 in the saved smoothed donut case (run_N60_eps3_3fd1a97c03af2168, theta128_phi128). The fine-grid peak sphere-integrated tangential electric magnitude occurs at frame 116, t=1.18974359. Integrated both difference panels against the saved sphere weights and reproduced the corresponding stored comparison curves. Checked the rendered PNG.

## 2026-12-05 | integrate angular maps into sphere convergence plotting

- Codex for Xiaodi integrated the tangential maps in src/fdtd/nonuniform_sphere_convergence.py for both new and replayed studies. src/fdtd/plot_sphere_tangential_map.py calls the same plotting function. The title uses the recorded polar and azimuthal sample counts. Updated src/README.md and the output checks in src/tests/test_nonuniform_material_study.py and src/tests/test_nonuniform_sphere_convergence.py.
- Replotted the two selected donut archives for 64, 128 and 256 points per angular coordinate. Verified the six exported PDF labels and visually checked the smoothed 128 by 128 PNG. All 13 nonuniform tests passed.

## 2026-12-05 | separate the default dipole solve and plot entries

- Codex for Xiaodi updated src/fdtd/fdtd_dipole_check.py, src/fdtd/plot_dipole_observer_sweep.py, src/tests/test_dipole_surface_samplings.py and src/README.md. Running the recorder saves or resumes sphere archives; the plot entry uses the same study location and the archived fields. Existing explicitly requested combined comparisons remain callable.
- A temporary two-grid FDTD run wrote four sphere archives and no figures. With the solver disabled, a separate plot invocation produced spatial, angular and pulse figures. All 33 dipole tests passed. Verification used temporary directories, without launching a production refinement.

## 2026-12-05 | compare recorded dipole fields on the sphere with the exact fields

- The dipole plot entry now evaluates full and tangential vector errors at the saved sphere points and times on the largest selected Yee grid. The lower panels plot relative space-time L2 errors as lines with markers for each angular sampling. The CSV stores the underlying fractions.
- Compared 64 by 64, 128 by 128 and 256 by 256 archives at N=272 (far_grid_refinement) and N=184 (dipole_angular_sweep_cpml). Added an exact-data check and a known vector perturbation check. All 34 dipole tests passed.

## 2026-12-05T02:23:45-05:00 | clarify-sphere-exact-label-start

- Actor/recorder: Codex for Xiaodi; local side conversation, main at 5670da9.
- Scope: clarify analytical-reference legend and distinguish small angular-sampling errors in src/fdtd/dipole_angular_comparison.py; regenerate the N272 sphere_exact PNG/PDF from saved data.
- Existing dirty source/docs/tests and untracked files predate this task; authorship of additional changes is not inferred. Preserve them. Prior sphere metric work is recorded above. Backup: /var/folders/lc/yc10msgn6xbb6r677rsnmyhm0000gn/T/sphere_plot_labels_bi7_bf3b.
- No Git state changes or remote fetch/publication; no production FDTD run requested. Verification pending.

## 2026-12-05T02:25:37-05:00 | clarify-sphere-exact-label-complete

- Codex for Xiaodi clarified the analytical legend and added distinct colors/markers, point percentages and explicitly zoomed error axes in src/fdtd/dipole_angular_comparison.py. Updated docs/PROJECT_STATUS.md and this timeline.
- Rebuilt src/outputs/fdtd_dipole/far_grid_refinement/observer_plots/sphere_exact_N272.png and .pdf from the three existing archives. The saved CSV values are exactly unchanged; replay with yee_solver.solve disabled confirmed no FDTD run.
- All three test_dipole_angular_comparison tests passed. Visually inspected the regenerated PNG: labels, legends and footnote are readable. No Git state changes, remote actions or publication.

## 2026-12-05 | select the recorded source for donut tangential maps

- Codex for Xiaodi (main at 5670da9) replaced the fixed J0=1 archive in src/fdtd/plot_sphere_tangential_map.py with selection against the current source parameters, functions and available grids. src/fdtd/nonuniform_sphere_convergence.py now carries the recorded amplitude into the tangential map title.
- Replayed the existing J0=1e9 donut archive run_N60_eps3_18838eb1b59bf622 for theta256_phi256, N88 and N108. Verified frame 116 at t=1.19178082, the saved PDF title, and rejection of an unrecorded amplitude. All 13 nonuniform tests passed. No new FDTD solve.

## 2026-12-05 | replace the current tangential figure on each successful plot

- Codex for Xiaodi, main at 5670da9. Updated src/fdtd/nonuniform_sphere_convergence.py and src/fdtd/plot_sphere_tangential_map.py so the normal study and plot entries refresh latest/theta*_phi*/tangential_map.png and .pdf for each material and smoothing width. The standalone default uses the finest pair. Selection checks the archived source and uses surface-file timestamps. Documented the paths in src/README.md.
- Exercised all three saved samplings of the smoothed donut with J0=1e9. Repeated the 256 by 256 plot and checked timestamps, both files against the original rendered bytes and the PDF title. All 13 nonuniform tests passed. Reran the three material tests after adding wrong-current and overwrite checks to src/tests/test_nonuniform_material_study.py.

## 2026-12-05 | select Yee grids before replaying dipole observer histories

- Codex for Xiaodi, main at 5670da9. Added SELECTED_N and --grids to src/fdtd/dipole_observer_sweep.py. The Run default is 128, 208, 272. Updated src/tests/test_dipole_observer_sweep.py to cover selecting a subset with an incomplete unselected grid and rejecting unavailable counts.
- Verified default and single-grid file selection against the actual far_grid_refinement archives. All five observer sweep tests passed. No production reconstruction was launched.

## 2026-12-05 | Chapter 6 dipole presentation figures

- Codex for Xiaodi copied the recorded sphere-versus-exact, near/far convergence, and direction-one far pulse figures to src/outputs/presentation/chapter6 in PDF and PNG, and verified all six copies byte for byte. Exterior figures use N=128,160,232,272 and six directions.
- Recomputed the sphere relative space-time L2 errors from the matching saved histories at 128 by 128 angular sampling. Full E/H orders over the four grids are 1.931 and 1.914. No FDTD solve.

## 2026-12-05 | reproducible Chapter 6 dipole orders and waveforms

- Codex for Xiaodi added src/fdtd/plot_dipole_chapter6.py and a --chapter6 mode in src/fdtd/plot_dipole_observer_sweep.py. Recorded both entry points in src/README.md. The chapter output replaces the previous fixed-N sphere figure with one spatial convergence figure and adds the intermediate observer d=5.
- Ran both plot entries on the N=128,160,232,272 archives. Checked PNG layout, PDF order labels, and direction-one estimates against the current observer orders.csv. The four relative sphere orders are 1.931 (E), 1.914 (H), 1.894 (Et), 1.910 (Ht). Five observer sweep tests passed. Source figures and raw recordings remain in their study folders.

## 2026-12-05T03:18:00-05:00 | curate Chapter 6 presentation folder

- Codex for Xiaodi, main at 5670da9. Removed the field comparison from src/fdtd/plot_dipole_chapter6.py and its chapter output. Indexed the four retained figure pairs in src/outputs/presentation/{README.md,manifest.json} and updated src/scripts/refresh_presentation_figures.py and src/README.md.
- Regenerated the four figures from saved N=128,160,232,272 results, checked all eight output paths against the manifest, and extracted text from all four PDFs.

## 2026-12-05T03:22:33-05:00 | nonuniform sphere estimated order

- Codex for Xiaodi, main at 5670da9. Updated src/fdtd/nonuniform_sphere_convergence.py and src/README.md so the sphere plot, terminal, CSV and NPZ report the same all-grid fitted order. Replayed the saved sigma=0 donut run 40b734bd17eb0a0c at 256 by 256. Confirmed its PDF labels agree with both saved tables. All 13 nonuniform tests passed and synthetic powers 1.4, 2, 3 were recovered within 0.000002.

## 2026-12-05T03:27:54-05:00 | separate nonuniform sphere time differences and order estimates

- Codex for Xiaodi, main at 5670da9. Restored the time curves in sphere_difference and saved all-grid estimated orders to sphere_order in src/fdtd/nonuniform_sphere_convergence.py. Removed absorber labels from the nonuniform figures. Updated src/README.md and both affected plot-output tests.
- Replayed donut case 40b734bd17eb0a0c at all three sphere samplings, verified PDF text and order values against the CSVs, and inspected the rendered time histories. All 13 nonuniform tests passed.

## 2026-12-05T03:30:45-05:00 | direct slope for nonuniform sphere differences

- Codex for Xiaodi, main at 5670da9. Changed src/fdtd/nonuniform_sphere_convergence.py and src/README.md to use ordinary log-log regression against the coarser physical spacing of each adjacent pair. Regenerated all three sphere samplings for the selected donut run. Verified archived slopes and PDF labels against scipy.stats.linregress. All 13 nonuniform tests passed.

## 2026-12-05T03:35:04-05:00 | second-order guide for nonuniform sphere figures

- Codex for Xiaodi on main. Updated src/fdtd/nonuniform_sphere_convergence.py, src/README.md and two nonuniform tests. The normal sphere comparison exports measured differences and plots an offset h-squared reference. Replayed case 40b734bd17eb0a0c at 64, 128 and 256 samples per angle with order estimation disabled. Verified PDFs, CSV headers and all 13 nonuniform tests.

## 2026-12-05T11:35:11-05:00 | readable nonuniform progress logs

- Codex for Xiaodi updated src/fdtd/nonuniform_sphere_convergence.py to print complete progress lines at five-second intervals and always print initialization and completion. Replaced carriage-return refreshes that were concatenated and truncated in the supplied terminal capture. Verified the actual callback using a controlled clock at 0, 10, 11, 506 and 892 steps, including throttling, full ETA and final output. The existing running process was left alone.

## 2026-12-05T14:02:43-05:00 | allow more than four nonuniform mesh levels

- Actor/recorder: Claude Code for Xiaodi, main at 78efd5b. Pre-existing uncommitted Run-setting edits in src/fdtd/nonuniform_sphere_convergence.py (MESH_LEVELS=5, REFINEMENT_RATIO=1.15, STUDY_ANGULAR_COUNTS adds 32) were present before this task; their author was not verified and they were preserved. The human's terminal run failed with "Material studies support three or four mesh levels."
- Changed src/fdtd/nonuniform_sphere_convergence.py (level check, --levels option, generic adjacent-pair CSV names, line styles/colors for more than three pairs) and src/fdtd/nonuniform_surface_results.py (loader accepts three or more archives). Pinned the default level count in src/tests/test_nonuniform_material_study.py and added a five-mesh record/replay test. Documented the setting in src/README.md and docs/PROJECT_STATUS.md.
- Verification: all 14 nonuniform tests passed. Running --plan-only on the actual settings produced five meshes (226 to 400 cells per axis), 908 steps and 17.68 GiB uncompressed per width. No production solve was run. Local disk had about 30 GiB free.

## 2026-12-05T14:10:00-05:00 | drop the 256 angular sampling from the five-level run

- Claude Code for Xiaodi, at Xiaodi's explicit choice. Changed STUDY_ANGULAR_COUNTS in src/fdtd/nonuniform_sphere_convergence.py to (32, 64, 128) and updated docs/PROJECT_STATUS.md. --plan-only now reports 4.37 GiB of uncompressed E/H per smoothing width (previously 17.68 GiB). No production solve was run.

## 2026-12-05T14:20:00-05:00 | observed angular-setting change after the 256 drop (correction to the previous entry)

- Recorded by Claude Code for Xiaodi. After the previous entry, src/fdtd/nonuniform_sphere_convergence.py was saved again (mtime 14:08:03 -05:00) with STUDY_ANGULAR_COUNTS = (32, 64, 128,256). Claude did not make this edit; the author is unverified (possibly a stale editor buffer). The 4.37 GiB figure in the previous entry therefore no longer describes the working tree; with 256 included, --plan-only reported 17.68 GiB per smoothing width. Not reverted pending the human's decision.

## 2026-12-05T14:25:00-05:00 | keep the 256 angular sampling

- Xiaodi explicitly chose to keep STUDY_ANGULAR_COUNTS = (32, 64, 128,256) in src/fdtd/nonuniform_sphere_convergence.py; Claude Code recorded the decision and updated docs/PROJECT_STATUS.md. Planned volume is 17.68 GiB uncompressed per smoothing width (about 35 GiB for both) with roughly 30 GiB of free local disk. No production solve was run.
