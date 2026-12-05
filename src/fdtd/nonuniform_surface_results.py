"""Read saved nonuniform Yee surface histories for spatial refinement comparisons."""
from pathlib import Path
from shutil import copyfileobj
from tempfile import mkdtemp
from zipfile import ZipFile

import numpy as np


def load_level_histories(paths, scratch):
    """Load NPZs in coarse-to-fine order. Return results, normals and area weights.

    E and H are read-only memmaps with shape (time, point, Cartesian component).
    Keep the caller-owned scratch directory until the comparison is finished.
    """
    paths = [Path(path) for path in paths]
    if len(paths) not in (3, 4):
        raise ValueError('Provide three or four surface archives in coarse-to-fine order.')

    results = []
    for path in paths:
        with np.load(path, allow_pickle=False) as archive:
            level = {key: archive[key] for key in
                     ('times', 'points', 'normals', 'weights', 'center', 'radius')}
            for key in ('epsilon_range', 'epsilon_smoothing_sigma', 'material_shape',
                        'material_note', 'pml_type', 'pml_cells', 'pml_length',
                        'n_theta', 'n_phi', 'physical_bounds'):
                if key in archive.files:
                    level[key] = archive[key]
            # Early cubic-grid archives stored scalar N and h instead of triples.
            for key, old_key in (('cells', 'N'), ('spacing', 'h')):
                level[key] = archive[key] if key in archive.files else np.repeat(archive[old_key], 3)
            if 'epsilon_range' not in level and {'eps_min', 'eps_max'} <= set(archive.files):
                level['epsilon_range'] = np.array([archive['eps_min'], archive['eps_max']])
        level = {key: value.item() if value.ndim == 0 else value for key, value in level.items()}
        points = level['points']
        if (points.ndim != 2 or points.shape[1] != 3 or level['normals'].shape != points.shape
                or level['weights'].shape != (len(points),)):
            raise ValueError(f'{path}: expected sphere points/normals (Q,3) and weights (Q,).')
        times = level['times']
        if times.ndim != 1 or len(times) < 2 or not np.all(np.diff(times) > 0):
            raise ValueError(f'{path}: expected strictly increasing sample times.')
        if results:
            for key in ('times', 'points', 'normals', 'weights', 'center', 'radius'):
                first = results[0][key]
                if (np.shape(level[key]) != np.shape(first)
                        or not np.allclose(level[key], first, rtol=1e-13, atol=1e-14)):
                    raise ValueError(f'{path}: {key} differs from the coarse archive.')
            for key in ('material_shape', 'epsilon_smoothing_sigma', 'pml_type', 'n_theta', 'n_phi'):
                if key in level and key in results[0] and level[key] != results[0][key]:
                    raise ValueError(f'{path}: {key} differs from the coarse archive.')
            if not np.all(level['spacing'] < results[-1]['spacing']):
                raise ValueError(f'{path}: expected decreasing spacing from coarse to fine.')
        results.append(level)

    scratch = Path(scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    directory = Path(mkdtemp(prefix='sphere-fields-', dir=scratch))
    for index, (path, level) in enumerate(zip(paths, results)):
        shape = (len(level['times']), len(level['weights']), 3)
        with ZipFile(path) as archive:
            for field in ('E', 'H'):
                dest = directory / f'level{index}_{field}.npy'
                with archive.open(field + '.npy') as source, dest.open('wb') as output:
                    copyfileobj(source, output, length=1024 * 1024)
                values = np.load(dest, mmap_mode='r', allow_pickle=False)
                if values.shape != shape:
                    raise ValueError(f'{path}: {field} has shape {values.shape}, expected {shape}.')
                level[field] = values
    return results, results[0]['normals'], results[0]['weights']
