# Project working draft

The main file is PROJECT_SUMMARY.tex. Each section is editable in
project_summary_sections/. Keep project_summary_assets/ with the source
when compiling locally or uploading to Overleaf. Use pdfLaTeX and compile
until cross-references resolve.

The report includes the mathematical formulation, grid selection, Yee FDTD,
PML, sphere extraction, exterior reconstruction, and verification examples.
Chapter 6 uses the completed 128/208/288-cell dipole sweep with 128 by 128
sphere samples and nine observation directions. The supporting direction
errors and fitted orders are saved as CSVs in project_summary_assets/data/.

The latest sources compiled successfully with the desktop LaTeX editor.
Current simulation settings and running experiments are described separately
in PROJECT_STATUS.md.
