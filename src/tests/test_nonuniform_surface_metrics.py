"""Compare disk-backed surface diagnostics with direct space-time quadrature."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fdtd"))
from nonuniform_sphere_convergence import LABELS, compare_levels
from sphere_error_analysis import sphere_quadrature


class SurfaceMetricTests(unittest.TestCase):
    def test_disk_histories_match_direct_quadrature(self):
        _, normals, weights = sphere_quadrature(0.8, np.zeros(3), 3, 7)
        times = np.array([0., 0.12, 0.35, 0.9])
        spacings = (0.2, 0.15, 0.1, 0.085)
        shape = (len(times), len(weights), 3)
        random = np.random.default_rng(82)
        exact = {field: random.normal(size=shape) for field in ("E", "H")}
        leading_error = {field: random.normal(size=shape) for field in ("E", "H")}

        levels = []
        with tempfile.TemporaryDirectory() as tmp:
            for i, h in enumerate(spacings):
                level = {"times": times, "spacing": (h, h, h)}
                for field in exact:
                    path = Path(tmp) / f"{field}{i}.npy"
                    np.save(path, exact[field] + h**2 * leading_error[field])
                    level[field] = np.load(path, mmap_mode="r")
                levels.append(level)
            table, curves = compare_levels(levels, normals, weights)

        for i, label in enumerate(LABELS):
            field = label[0]
            fields = [exact[field] + h**2 * leading_error[field] for h in spacings]
            if label.endswith("t"):
                fields = [v - np.sum(v * normals, axis=-1, keepdims=True) * normals
                          for v in fields]
            a, b, c, d = fields
            surface_sq = np.array([np.einsum("q,tqk,tqk->t", weights, v, v)
                                   for v in (a - b, b - c, c - d, d)])
            d1, d2, d3, fine = np.sqrt(np.trapezoid(surface_sq, x=times, axis=1))
            np.testing.assert_allclose(curves[i], np.sqrt(surface_sq[:3] / surface_sq[3].max()))
            np.testing.assert_allclose(table[i], [
                d1, d2, d3, d1 / fine, d2 / fine, d3 / fine, 2., 2.,
                (d3 / fine) / ((spacings[2] / spacings[3])**2 - 1),
            ])
