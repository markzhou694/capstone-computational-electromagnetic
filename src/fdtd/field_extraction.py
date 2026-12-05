"""Sample native Yee fields on a sphere enclosing custom_current.

Run this file to preview the sampling geometry (no FDTD simulation).
Use extract_sphere(result) to sample an existing solver result at its time.
All coordinates and times use the solver's units.
"""

import numpy as np
import fdtd_3d
from plot_fields import save_sphere_samples

RADIUS = None       # None: preview automatically encloses the source and dielectric.
N_THETA =48       # Latitude rings, excluding the poles.
N_PHI =48         # Samples per ring; no additional pole samples.


def sphere_points(physical_bounds, radius=None, n_theta=16, n_phi=32):
    """Return sphere geometry: points/normals (M,3), center, radius and bounds.

    M = n_theta*n_phi. Latitude midpoints exclude both poles.
    Angles are uniformly spaced, NOT equal-area quadrature points.
    The sphere strictly encloses CUSTOM_RADIUS and stays inside physical_bounds.
    Keep custom-current settings unchanged between solving and extraction.
    """
    bounds = np.asarray(physical_bounds, dtype=float)
    center = np.asarray(fdtd_3d.CUSTOM_CENTER, dtype=float)
    source_radius = float(fdtd_3d.CUSTOM_RADIUS)
    if bounds.shape != (3, 2) or not np.isfinite(bounds).all():
        raise ValueError("physical_bounds must be a finite (3,2) array.")
    if center.shape != (3,) or not np.isfinite(center).all():
        raise ValueError("CUSTOM_CENTER must contain three finite coordinates.")
    if not isinstance(n_theta, int) or not isinstance(n_phi, int) or n_theta < 1 or n_phi < 3:
        raise ValueError("Require integer n_theta >= 1 and n_phi >= 3.")
    distance = min(np.min(center - bounds[:, 0]), np.min(bounds[:, 1] - center))
    if radius is None:
        radius = (source_radius + distance) / 2
    if not 0 < source_radius < radius < distance:
        raise ValueError("Require 0 < source radius < sphere radius < nearest physical wall.")

    theta = (np.arange(n_theta) + 0.5) * np.pi / n_theta
    phi = np.arange(n_phi) * 2 * np.pi / n_phi
    theta, phi = np.meshgrid(theta, phi, indexing="ij")
    normals = np.column_stack((
        (np.sin(theta) * np.cos(phi)).ravel(),
        (np.sin(theta) * np.sin(phi)).ravel(),
        np.cos(theta).ravel(),
    ))
    return dict(points=center + radius * normals, normals=normals,
                center=center, radius=radius, source_radius=source_radius,
                physical_bounds=bounds.copy(), n_theta=n_theta, n_phi=n_phi)


def trilinear_sampler(axes, points):
    """Prepare the eight interpolation weights for each fixed point of shape (M,3).

    The returned function takes one field component on these native Yee axes
    and returns its M interpolated values, in the original order of the points.
    """
    points = np.asarray(points, dtype=float)
    if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
        raise ValueError("points must be a finite (M,3) array.")
    if len(axes) != 3:
        raise ValueError("Provide three coordinate axes.")
    shape = tuple(len(axis) for axis in axes)
    indices, fractions = [], []
    for direction, axis in enumerate(axes):
        axis = np.asarray(axis)
        if axis.ndim != 1 or len(axis) < 2 or not np.isfinite(axis).all() or np.any(np.diff(axis) <= 0):
            raise ValueError("Each axis needs at least two increasing finite coordinates.")
        coordinate = points[:, direction]
        if np.any(coordinate < axis[0]) or np.any(coordinate > axis[-1]):
            raise ValueError("Sphere points lie outside the component's interpolation grid.")
        index = np.searchsorted(axis, coordinate, side="right") - 1
        index = np.clip(index, 0, len(axis) - 2)
        fraction = (coordinate - axis[index]) / (axis[index + 1] - axis[index])
        indices.append((index, index + 1))
        fractions.append((1 - fraction, fraction))

    i, j, k = indices
    u, v, w = fractions
    corners = []
    for di in (0, 1):
        for dj in (0, 1):
            for dk in (0, 1):
                corners.append(((i[di], j[dj], k[dk]), u[di] * v[dj] * w[dk]))

    count = len(points)
    def sample(values):
        values = np.asarray(values)
        if values.shape != shape:
            raise ValueError("Field shape must match its coordinate axes.")
        result = np.zeros(count, dtype=np.result_type(values.dtype, float))
        for indices, weight in corners:
            result += weight * values[indices]
        return result

    return sample


def trilinear(values, axes, points):
    """Interpolate one component on its own Yee grid, without extrapolation."""
    return trilinear_sampler(axes, points)(values)


def extract_sphere(result, radius=None, n_theta=16, n_phi=32):
    """Return geometry plus electric/magnetic arrays (M,3) at result['time'].

    Columns are Cartesian x,y,z components, not spherical components.
    E/H are already time-aligned by yee_solver. No cell-center averaging.
    Requires physical_bounds, nodes, centers and full-grid solver fields.
    This extracts one snapshot, not a time history or a surface integral.
    """
    sphere = sphere_points(result["physical_bounds"], radius, n_theta, n_phi)
    x, y, z = result["nodes"]
    xc, yc, zc = result["centers"]
    electric_axes = ((xc, y, z), (x, yc, z), (x, y, zc))
    magnetic_axes = ((x, yc, zc), (xc, y, zc), (xc, yc, z))
    for name, axes in (("electric", electric_axes), ("magnetic", magnetic_axes)):
        components = []
        for field, coordinates in zip(result[name], axes):
            components.append(trilinear(field, coordinates, sphere["points"]))
        sphere[name] = np.column_stack(components)
    sphere["time"] = result["time"]
    return sphere


def main():
    """Preview the source, dielectric sphere and extraction points without solving."""
    bounds = np.array((fdtd_3d.X_RANGE, fdtd_3d.Y_RANGE, fdtd_3d.Z_RANGE), dtype=float)
    cells = (fdtd_3d.NX, fdtd_3d.NY, fdtd_3d.NZ)
    spacing = (bounds[:, 1] - bounds[:, 0]) / cells
    pml_cells = (fdtd_3d.pml_length_to_cells(fdtd_3d.PML_length, bounds, cells)
                 if fdtd_3d.USE_PML else 0)
    physical_bounds = bounds + np.column_stack((pml_cells*spacing, -pml_cells*spacing))
    source_center = np.asarray(fdtd_3d.CUSTOM_CENTER, dtype=float)
    material_center = np.asarray(fdtd_3d.SPHERE_CENTER, dtype=float)
    material_radius = float(fdtd_3d.SPHERE_RADIUS)
    has_dielectric = fdtd_3d.SPHERE_EPSILON != 1.0
    radius = RADIUS
    if radius is None and has_dielectric:
        filter_reach = np.linalg.norm(spacing * fdtd_3d.gaussian_radius_cells(spacing))
        material_extent = np.linalg.norm(material_center - source_center) + material_radius + filter_reach
        enclosed_radius = max(float(fdtd_3d.CUSTOM_RADIUS), material_extent)
        wall_distance = min(np.min(source_center - physical_bounds[:, 0]),
                            np.min(physical_bounds[:, 1] - source_center))
        cell_diagonal = np.linalg.norm(spacing)
        lower = enclosed_radius + cell_diagonal
        upper = wall_distance - cell_diagonal
        if lower >= upper:
            raise ValueError("No room for a sphere with one cell diagonal of clearance on both sides.")
        radius = (lower + upper) / 2
    sphere = sphere_points(physical_bounds, radius, N_THETA, N_PHI)
    if has_dielectric:
        sphere.update(material_center=material_center, material_radius=material_radius)
    path = save_sphere_samples(sphere)
    print(f"Sphere radius: {sphere['radius']:g}; samples: {len(sphere['points'])}")
    print(f"Saved: {path}")
    return sphere


if __name__ == "__main__":
    sphere = main()
