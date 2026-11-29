"""Freeze report data and figures from saved experiments; no FDTD simulation.

Run from any directory. Outputs belong to docs/project_summary_assets/.
Run again only when intentionally refreshing the report's evidence snapshot.
Compile docs/PROJECT_SUMMARY.tex twice after refreshing.
"""
from pathlib import Path
from datetime import datetime
import hashlib
import json
import shutil
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/fdtd'))
import yee_solver
import sphere_error_analysis as sphere
import plot_fields


def main():
    def forbid_solve(*args, **kwargs):
        raise RuntimeError('Report preparation must not run FDTD.')
    yee_solver.solve = forbid_solve
    assets = ROOT / 'docs/project_summary_assets'
    data_dir = assets / 'data'
    data_dir.mkdir(parents=True, exist_ok=True)
    sources = []

    def snapshot(source):
        target = data_dir / source.name
        shutil.copy2(source, target)
        sources.append(dict(path=str(source.relative_to(ROOT)),
                            snapshot=str(target.relative_to(assets)),
                            sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
        return target

    table_path = snapshot(ROOT / 'src/outputs/sphere_verification/sphere_convergence.csv')
    table = np.atleast_1d(np.genfromtxt(table_path, delimiter=',', names=True))
    results = []
    for row in table:
        path = snapshot(ROOT / f"src/outputs/sphere_verification/sphere_N{int(row['N'])}.npz")
        with np.load(path) as saved:
            result = {key: saved[key] for key in saved.files}
        np.testing.assert_allclose(result['h'], row['h'], rtol=1e-12)
        for field in ('E', 'H', 'Et', 'Ht'):
            np.testing.assert_allclose(result['relative_time_l2_'+field], row['error_'+field], rtol=1e-12)
        if results:
            for key in ('radius','center','p0','epsilon','mu','pulse_duration','end_time',
                        'cfl','n_theta','n_phi','box_half_width','phase_tol_deg'):
                np.testing.assert_array_equal(result[key], results[0][key])
        results.append(result)
    sphere.save_plots(results, assets)
    rows = []
    for row in table:
        values = [f"{int(row['N'])}", f"{row['h']:.6f}", f"{row['dt']:.6f}"]
        values += [f"{100*row['error_'+name]:.4f}" for name in ('E','H','Et','Ht')]
        rows.append(' & '.join(values) + r' \\')
    (assets/'sphere_rows.tex').write_text('\n'.join(rows)+'\n')
    orders = {name:float(np.polyfit(np.log(table['h']), np.log(table['error_'+name]), 1)[0])
              for name in ('E','H','Et','Ht')}
    for directory, filename, label in (
        ('analytic_dipole','analytic_dipole_validation.npz','Surface integral'),
        ('fdtd_dipole','fdtd_dipole_validation.npz','Surface integral'),
        ('spherical_dipole','spherical_dipole_validation.npz','Spherical modes')):
        path = snapshot(ROOT/'src/outputs'/directory/filename)
        with np.load(path) as saved:
            values = {key:saved[key] for key in saved.files}
        if directory == 'fdtd_dipole':
            plot_fields.save_fdtd_dipole_error(values, assets)
        if directory == 'spherical_dipole':
            plot_fields.save_dipole_comparison(values, assets, method_label=label)
    manifest = dict(created=datetime.now().astimezone().isoformat(timespec='seconds'),
                    sources=sources, fitted_orders=orders,
                    note='Saved experiments, not new simulations. Each experiment has its own parameters.')
    (assets/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(orders, indent=2))
    print('Frozen report assets:', assets)


if __name__ == '__main__':
    main()
