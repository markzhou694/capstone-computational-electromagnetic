"""Exercise the nonuniform surface study with four and five small Yee grids."""
import csv
import io
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
import nonuniform_sphere_convergence as study


class NonuniformMaterialStudyTests(unittest.TestCase):
    def test_default_run_dispatch(self):
        with patch.object(study.fdtd_3d, 'EPSILON_SMOOTHING_SIGMA'), \
             patch.object(study.fdtd_3d, 'configure_grid',
                          side_effect=[{'cells': (60,)*3}, {'cells': (65,)*3}]), \
             patch.object(study.field_extraction, 'RADIUS'), \
             patch.object(study, 'MESH_LEVELS', 4), \
             patch.object(study, 'run_material_study') as run:
            sigmas = []
            run.side_effect = lambda *args, **kwargs: sigmas.append(study.fdtd_3d.EPSILON_SMOOTHING_SIGMA)
            study.cli([])
            self.assertEqual(sigmas, [0, 0.01])
            self.assertEqual(study.field_extraction.RADIUS, 0.48)
            for call in run.call_args_list:
                self.assertEqual(call.kwargs['materials'], ('donut',))
                self.assertEqual(call.kwargs['base_cells'], 66)
                self.assertEqual(call.kwargs['levels'], 4)

    def test_existing_setup_is_reused_only_when_it_matches(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            group = Path(tmp)
            old = dict(meshes=[dict(cells=[192]*3)], parameters=dict(SPHERE_EPSILON=1.5))
            manifest = group / 'study.json'
            manifest.write_text(json.dumps(old))
            self.assertEqual(study.study_directory(group, old), group)
            new = dict(old, parameters=dict(SPHERE_EPSILON=5))
            dest = study.study_directory(group, new)
            self.assertNotEqual(dest, group)
            self.assertEqual(dest, study.study_directory(group, new))
            self.assertEqual(json.loads(manifest.read_text()), old)

    def test_record_and_replot_three_samplings_from_one_solve_per_mesh(self):
        self._record_and_replot((24, 30, 34, 42))

    def test_five_mesh_levels(self):
        self._record_and_replot((24, 30, 34, 42, 48))

    def _record_and_replot(self, grids):
        material = "graded_ellipsoid"
        counts = (4, 6, 8)
        pairs = len(grids) - 1
        bounds = (-0.5, 0.5)
        with ExitStack() as stack:
            output = Path(stack.enter_context(tempfile.TemporaryDirectory()))
            stack.enter_context(redirect_stdout(io.StringIO()))
            stack.enter_context(patch.multiple(
                study.fdtd_3d, X_RANGE=bounds, Y_RANGE=bounds, Z_RANGE=bounds,
                NX=24, NY=24, NZ=24, T_END=2.0, USE_PML=True,
                PML_length=0.08, PML_CELLS=2, CUSTOM_RADIUS=0.08,
                SPHERE_RADIUS=0.09, SPHERE_EPSILON=2, CUSTOM_DIRECTION=(0, 0, 1), PML_TYPE="cpml", EPSILON_SMOOTHING_SIGMA=0.01))
            stack.enter_context(patch.object(study.freq, "PHASE_TOL_DEG", 180.))
            stack.enter_context(patch.object(study.field_extraction, "RADIUS", 0.26))
            stack.enter_context(patch.multiple(
                study, T_END=0.5, MAX_DT=0.01, RUN_MATERIAL=material, RUN_SIGMAS=(0.01,),
                RUN_RADIUS=0.26, BASE_CELLS=24, STUDY_ANGULAR_COUNTS=counts,
                REFINEMENT_RATIO=1.18, MESH_LEVELS=len(grids)))

            study.run_material_study(output, [material], counts, plan_only=True,
                                     levels=len(grids))
            self.assertFalse(any(output.iterdir()))
            with patch.object(study, "solve", wraps=study.solve) as solve:
                study.cli(['--output-dir', str(output)])
            self.assertEqual([call.kwargs["cells"] for call in solve.call_args_list],
                             [(n, n, n) for n in grids])

            group = output / material / "sigma_0.01"
            case, = group.glob("run_*")
            for suffix in ("png", "pdf"):
                self.assertGreater((case / f"epsilon_N{grids[0]}.{suffix}").stat().st_size, 0)
            surfaces = case / "surfaces"
            self.assertEqual(len(list(surfaces.glob("N*/*.npz"))), len(grids)*len(counts))
            before_replay = {}
            for count in counts:
                tag = f"{material}_eps2_sigma0.01_R0.26_J0_0_1_cpml_T0.5_theta{count}_phi{count}"
                grids_tag = "-".join(f"N{n}" for n in grids)
                points, normals, weights = study.sphere_quadrature(
                    0.26, np.zeros(3), count, count)
                self.assertAlmostEqual(weights.sum(), 4*np.pi*0.26**2)
                tangential = []
                common_times = None
                for n in grids:
                    path = surfaces / f"N{n}" / f"sphere_{tag}_N{n}.npz"
                    with np.load(path, allow_pickle=False) as data:
                        self.assertEqual(data["material_shape"].item(), material)
                        self.assertEqual(data["n_theta"].item(), count)
                        self.assertEqual(data["n_phi"].item(), count)
                        times = data["times"]
                        self.assertEqual(times[0], 0.)
                        self.assertAlmostEqual(times[-1], 0.5)
                        self.assertLessEqual(np.max(np.diff(times)), 0.01 + 1e-14)
                        if common_times is None:
                            common_times = times
                        np.testing.assert_array_equal(times, common_times)
                        np.testing.assert_allclose(data["points"], points)
                        np.testing.assert_allclose(data["normals"], normals)
                        np.testing.assert_allclose(data["weights"], weights)
                        for key in ("E", "H"):
                            field = data[key]
                            self.assertEqual(field.shape, (len(times), count**2, 3))
                            self.assertTrue(np.isfinite(field).all())
                            np.testing.assert_array_equal(field[0], 0.)
                            self.assertGreater(np.linalg.norm(field), 0.)
                        electric = data["E"]
                        normal_component = np.sum(electric*normals, axis=-1, keepdims=True)
                        tangential.append(electric - normal_component*normals)

                def squared_norm(fields):
                    surface = np.sum(fields**2 * weights[None, :, None], axis=(1, 2))
                    return np.sum(np.diff(common_times) * (surface[1:] + surface[:-1]) / 2)

                expected = [np.sqrt(squared_norm(a-b) / squared_norm(tangential[-1]))
                            for a, b in zip(tangential, tangential[1:])]
                figures = case / f"theta{count}_phi{count}"
                table_path = figures / f"convergence_{tag}_{grids_tag}.csv"
                before_replay[table_path] = table_path.read_bytes()
                with table_path.open() as stream:
                    rows = {row["field"]: row for row in csv.DictReader(stream)}
                self.assertEqual(set(rows), {"E", "H", "Et", "Ht"})
                reported = [float(rows["Et"][f"relative_D_{i}_{i+1}"])
                            for i in range(1, len(grids))]
                np.testing.assert_allclose(reported, expected, rtol=1e-10)
                with np.load(figures/f'convergence_data_{tag}_{grids_tag}.npz') as data:
                    np.testing.assert_array_equal(data['cells'][:, 0], grids)
                    self.assertEqual(data['adjacent_peak_normalized'].shape,
                                     (4, pairs, len(common_times)))
                    self.assertEqual(data['metrics'].shape, (4, 2*pairs))
                for stem in ("sphere_difference", "sphere_order", "convergence_comparison",
                             f"tangential_map_N{grids[-2]}_N{grids[-1]}"):
                    self.assertGreater((figures / f"{stem}.pdf").stat().st_size, 0)

            figure = case / "theta4_phi4" / "sphere_difference.pdf"
            latest = group / "latest" / "theta4_phi4" / "tangential_map.pdf"
            archived_map = case / "theta4_phi4" / f"tangential_map_N{grids[-2]}_N{grids[-1]}.pdf"
            self.assertEqual(latest.read_bytes(), archived_map.read_bytes())
            with patch.object(study.fdtd_3d, 'CUSTOM_AMPLITUDE', -123):
                with self.assertRaises(FileNotFoundError):
                    study.run_material_study(output, [material], counts, plot_only=True,
                                             levels=len(grids))
            latest.write_bytes(b"previous plot")
            figure.unlink()
            # Replay and resume a mixed archive containing one pre-parameter filename.
            first = next((surfaces / "N24").glob("sphere_*_theta4_phi4_N24.npz"))
            first.rename(first.with_name("sphere_N24_theta4_phi4.npz"))
            with patch("plot_gaussian_epsilon.save_preview", side_effect=AssertionError("Unexpected preview")), \
                 patch.object(study, "solve", side_effect=AssertionError("Repeated Yee solve")):
                study.run_material_study(output, [material], counts, plot_only=True,
                                         levels=len(grids))
            self.assertGreater(figure.stat().st_size, 0)
            self.assertEqual(latest.read_bytes(), archived_map.read_bytes())
            for table_path, original in before_replay.items():
                self.assertEqual(table_path.read_bytes(), original)

            with patch.object(study, "solve", side_effect=AssertionError("Repeated Yee solve")):
                study.run_material_study(output, [material], counts, levels=len(grids))


if __name__ == "__main__":
    unittest.main()
