"""Map tangential fields and adjacent-grid differences from saved sphere data."""
from pathlib import Path
import json

import numpy as np

import fdtd_3d
import nonuniform_sphere_convergence as study_run


# Select a saved study, two Yee grids, and one common sphere sampling.
STUDY = None  # None selects saved data matching the active source. Set a path to replay a chosen run.
GRIDS = None  # Use the two finest recorded Yee grids, or specify (coarse, fine).
ANGULAR_COUNT = 256


def current_study(grids, count):
    material = study_run.RUN_MATERIAL
    group = (study_run.OUTPUT_DIR / f'{material}_{study_run.MESH_LEVELS}levels'
             / material / f'sigma_{float(fdtd_3d.EPSILON_SMOOTHING_SIGMA)}')
    return study_run.latest_surface_study(group, (count,), grids, study_run.RUN_RADIUS)


def plot_maps(study, grids, count, *, refresh_latest=False):
    """Use the frame maximizing the fine-grid area-weighted tangential E norm."""
    saved = json.loads((study / 'study.json').read_text())
    coarse_n, fine_n = grids or [mesh['cells'][0] for mesh in saved['meshes'][-2:]]
    if coarse_n >= fine_n:
        raise ValueError('Give the coarse grid first.')
    with (np.load(study_run.archive_path(study, (coarse_n,)*3, count, saved)) as coarse,
          np.load(study_run.archive_path(study, (fine_n,)*3, count, saved)) as fine):
        for key in ('times', 'points', 'normals', 'weights'):
            np.testing.assert_allclose(coarse[key], fine[key], rtol=1e-13, atol=1e-14)
        directory = study / f'theta{count}_phi{count}'
        for archive in (coarse, fine):
            if 'study_config' in archive and json.loads(archive['study_config'].item()) != saved:
                raise ValueError(f'Surface metadata differs from {study / "study.json"}')
        amplitude = saved['parameters']['CUSTOM_AMPLITUDE']
        print(f'Reading {study}, J0={amplitude:g}', flush=True)
        result = study_run.save_tangential_map(coarse, fine, fine['normals'], fine['weights'],
                                               directory, float(fine['epsilon_smoothing_sigma']), amplitude)
    if refresh_latest:
        group = study.parent if study.name.startswith('run_') else study
        study_run.refresh_tangential_map(directory / f'tangential_map_N{coarse_n}_N{fine_n}', group, count)
    return result


if __name__ == '__main__':
    plot_maps(STUDY or current_study(GRIDS, ANGULAR_COUNT), GRIDS, ANGULAR_COUNT,
              refresh_latest=STUDY is None)
