"""Rebuild presentation figures from saved results; never run FDTD.

Run: python src/scripts/refresh_presentation_figures.py
Outputs: src/outputs/presentation/{case}/*.png and *.pdf, plus source manifest.
The sphere CSV selects the active sweep; unrelated old NPZ files are ignored.
Current-source FFT is explicitly recomputed from today's source settings.
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC/'fdtd'))
import matplotlib
matplotlib.use('Agg')
import plot_fields as plots
import sphere_error_analysis as sphere
import freq
import fdtd_3d


def load_arrays(path):
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def main():
    source = SRC/'outputs'
    destination = source/'presentation'
    destination.mkdir(parents=True, exist_ok=True)
    manifest = {'sources': [], 'figures': [], 'skipped': [],
                'note': 'Saved experiments retain their own parameters. No FDTD solves. '
                        'Current-source FFT uses current fdtd_3d.py settings.'}

    def record(path, files):
        manifest['sources'].append({'path': str(path.relative_to(SRC)),
                                   'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        for file in files:
            file = Path(file)
            for suffix in ('.png','.pdf'):
                name = str(file.with_suffix(suffix).relative_to(destination))
                if name not in manifest['figures']: manifest['figures'].append(name)

    table_path=source/'sphere_verification'/'sphere_convergence.csv'
    if table_path.exists():
        table=np.atleast_1d(np.genfromtxt(table_path, delimiter=',', names=True))
        results=[]
        for row in table:
            path=table_path.parent/f"sphere_N{int(row['N'])}.npz"
            result=load_arrays(path)
            np.testing.assert_allclose(result['h'],row['h'],rtol=1e-12)
            for label in ('E','H','Et','Ht'):
                np.testing.assert_allclose(result['relative_time_l2_'+label],row['error_'+label],rtol=1e-12)
            if results:
                for key in ('radius','center','p0','epsilon','mu','pulse_duration','end_time',
                            'n_theta','n_phi','box_half_width','phase_tol_deg'):
                    np.testing.assert_array_equal(result[key],results[0][key],err_msg=f'Mixed sweep: {key}')
            results.append(result)
            record(path,[])
        paths=sphere.save_plots(results,destination/'sphere_verification')
        record(table_path,paths)
        points,normals,weights=sphere.sphere_quadrature(float(results[0]['radius']),results[0]['center'],
                                                       int(results[0]['n_theta']),int(results[0]['n_phi']))
        # Actual finest-grid physical domain; the source is an ideal point.
        width=float(results[-1]['box_half_width']-results[-1]['pml_length'])
        geometry=dict(epsilon=results[0]["epsilon"], points=points,center=results[0]['center'],radius=float(results[0]['radius']),
                      source_radius=0.,physical_bounds=np.array([[-width,width]]*3))
        path=plots.save_sphere_samples(geometry,destination/'sphere_verification')
        record(table_path,[path])

    for directory, filename, method in (
        ('analytic_dipole','analytic_dipole_validation.npz','Surface integral'),
        ('fdtd_dipole','fdtd_dipole_validation.npz','Surface integral'),
        ('spherical_dipole','spherical_dipole_validation.npz','Spherical modes')):
        path=source/directory/filename
        if not path.exists():
            manifest['skipped'].append(str(path.relative_to(SRC)));continue
        data=load_arrays(path)
        out=destination/directory
        paths=[plots.save_dipole_comparison(data,out,method_label=method),
               plots.save_reconstruction_error(data,out,reference_label='Exact')]
        if directory=='fdtd_dipole': paths.append(plots.save_fdtd_dipole_error(data,out))
        record(path,paths)

    directory=source/'near_to_far_field'
    for filename,renderer in (('exterior_fields.npz',plots.save_exterior_fields),
                              ('reconstruction_validation.npz',plots.save_reconstruction_error)):
        path=directory/filename
        if path.exists(): record(path,[renderer(load_arrays(path),destination/'near_to_far_field')])
        else: manifest['skipped'].append(str(path.relative_to(SRC)))

    path=source/'pml_error_history.csv'
    if path.exists():
        data=np.genfromtxt(path,delimiter=',',names=True)
        out=destination/'pml'
        paths=[plots.save_error_history(data['time'],data['peak_normalized_E'],data['peak_normalized_H'],out),
               plots.save_error_norms(data['time'],data['absolute_L2_E'],data['absolute_L2_H'],
                                      data['reference_L2_E'],data['reference_L2_H'],out)]
        record(path,paths)

    times,waveform,frequency,spectrum=freq.current_spectrum(freq.DT,freq.END_TIME)
    cutoff,retained=freq.energy_cutoff(frequency,spectrum,freq.ENERGY_FRACTION)
    path=plots.save_current_spectrum(times,waveform,frequency,spectrum,destination/'current_source',
                                    f_max=freq.F_MAX,energy_fraction=retained,
                                    cutoff_frequency=cutoff,energy_target=freq.ENERGY_FRACTION)
    np.savez(destination/'current_source'/'spectrum.npz',times=times,waveform=waveform,
             frequency=frequency,spectrum=spectrum,retained=retained,cutoff=cutoff)
    record(SRC/'fdtd'/'fdtd_3d.py',[path]);record(SRC/'fdtd'/'freq.py',[])
    manifest['skipped'].append('Volume-field snapshots/animations and PML final slices: '
                               'raw volume/frame data are not archived; styles apply on next run.')
    # Chapter 6 figures are rebuilt separately from the selected dipole archives.
    chapter = destination / 'chapter6'
    for pattern in ('sphere_convergence.pdf', 'convergence_near_far.pdf', 'direction*_d*.pdf'):
        for pdf in sorted(chapter.glob(pattern)):
            if pdf.with_suffix('.png').is_file():
                for suffix in ('.pdf', '.png'):
                    manifest['figures'].append(str(pdf.with_suffix(suffix).relative_to(destination)))
    (destination/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (destination/'README.md').write_text('''# Presentation figures

White-background, 300 dpi PNG and vector PDF versions. Use PDF in LaTeX and
PNG in slides. All coordinates, times and frequencies use solver units.

- [Chapter 6](chapter6/): dipole convergence on the sphere, convergence across observation distances, and pulse errors. Rebuild with `python src/fdtd/plot_dipole_chapter6.py`.
- sphere_verification: active convergence sweep, peak-normalized sphere errors,
  and its sampling geometry. Error fractions are displayed as percent.
- analytic_dipole: exact surface data -> direct integral vs exact exterior field.
- fdtd_dipole: FDTD surface data -> direct integral vs exact exterior field.
- spherical_dipole: saved spherical-mode benchmark vs exact exterior field.
- near_to_far_field: saved exterior reconstruction and its FDTD reference check.
- pml: saved PML/reference errors.
- current_source: FFT recomputed from current fdtd_3d source settings; this is
  separate from the dipole benchmark source used by sphere_verification.

Each directory is a separate experiment, not a matched cross-method comparison.
The black dashed convergence line is an h^2 guide; p is fitted from saved data.
No smoothing, data removal or new FDTD simulations are used. Source paths and
hashes are in manifest.json. Original NPZ/CSV results are left untouched.
Rebuild with: python src/scripts/refresh_presentation_figures.py
''')
    print(f"Exported {len(manifest['figures'])//2} figure pairs to {destination}")
    for message in manifest['skipped']: print('Not regenerated:',message)
    return manifest


if __name__=='__main__':
    main()
