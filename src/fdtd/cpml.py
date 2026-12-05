"""Unsplit CPML derivatives on the native Yee grids; NumPy only.

For each derivative D along an axis, use D/kappa + psi, with
    psi_new = b*psi_old + a*D,
    b = exp[-(sigma/kappa + alpha)*dt/epsilon_background],
    a = sigma*(b-1)/(sigma*kappa + kappa**2*alpha).
E and H use the same matched stretching, sampled at their own locations.
Only layer samples carry memory. See yee_fdtd.pdf, Section 6.3, Eqs. 22--24,
and Roden & Gedney (2000), doi:10.1002/1098-2760(20001205)27:5<334::AID-MOP14>3.0.CO;2-A.
"""

import numpy as np


def make_memory(coordinates, physical_bounds, thickness, sigma_max, order,
                epsilon_background, dt, kappa_max=1.0, alpha_max=0.05):
    """Return two derivative-memory dictionaries per field component.

    coordinates gives the three sparse xyz grids at the curl output locations:
    full H grids, or the PEC-interior update part of each E grid.
    sigma_max and alpha_max have electric-conductivity units; magnetic losses
    are matched by sigma_m/mu_b=sigma_e/epsilon_b (likewise for alpha).
    The returned psi arrays contain only the two absorbing slabs along the
    derivative axis, including edge/corner overlaps as separate derivatives.
    """
    memory = []
    for component, xyz in enumerate(coordinates):
        shape = np.broadcast_shapes(*(q.shape for q in xyz))
        component_memory = []
        for axis in ((component+1) % 3, (component+2) % 3):
            coordinate = np.asarray(xyz[axis]).reshape(-1)
            low, high = physical_bounds[axis]
            depth = np.maximum(np.maximum(low-coordinate, coordinate-high), 0.)
            indices = np.flatnonzero(depth > 0)
            fraction = np.clip(depth[indices]/thickness[axis], 0., 1.)
            sigma = sigma_max[axis]*fraction**order
            kappa = 1 + (kappa_max-1)*fraction**order
            alpha = alpha_max*(1-fraction)
            b_minus_one = np.expm1(-(sigma/kappa+alpha)*dt/epsilon_background)
            denominator = sigma*kappa + kappa**2*alpha
            a = np.divide(sigma*b_minus_one, denominator,
                          out=np.zeros_like(sigma), where=denominator > 0)
            coefficient_shape = [1, 1, 1]
            coefficient_shape[axis] = len(indices)
            memory_shape = list(shape)
            memory_shape[axis] = len(indices)
            selection = [slice(None)]*3
            selection[axis] = indices
            component_memory.append(dict(
                selection=tuple(selection),
                a=a.reshape(coefficient_shape),
                b=(1+b_minus_one).reshape(coefficient_shape),
                inverse_kappa=(1/kappa).reshape(coefficient_shape),
                psi=np.zeros(memory_shape)))
        memory.append(tuple(component_memory))
    return tuple(memory)


def filter_derivative(derivative, memory, *, update_memory=True):
    """Replace a freshly computed derivative by D/kappa+psi, in place.

    update_memory=False predicts the next derivative for output alignment
    without advancing the actual simulation's convolution history.
    """
    if memory["psi"].size == 0:
        return derivative
    selection = memory["selection"]
    raw = derivative[selection]
    psi_new = memory["b"]*memory["psi"] + memory["a"]*raw
    derivative[selection] = memory["inverse_kappa"]*raw + psi_new
    if update_memory:
        memory["psi"][...] = psi_new
    return derivative


def curl_e(electric, spacing, memory, *, update_memory=True):
    """CPML curl(E), evaluated on full H grids; electric is never modified."""
    ex, ey, ez = electric
    dx, dy, dz = spacing
    cx = filter_derivative(np.diff(ez, axis=1)/dy, memory[0][0], update_memory=update_memory)
    cx -= filter_derivative(np.diff(ey, axis=2)/dz, memory[0][1], update_memory=update_memory)
    cy = filter_derivative(np.diff(ex, axis=2)/dz, memory[1][0], update_memory=update_memory)
    cy -= filter_derivative(np.diff(ez, axis=0)/dx, memory[1][1], update_memory=update_memory)
    cz = filter_derivative(np.diff(ey, axis=0)/dx, memory[2][0], update_memory=update_memory)
    cz -= filter_derivative(np.diff(ex, axis=1)/dy, memory[2][1], update_memory=update_memory)
    return cx, cy, cz


def curl_h(magnetic, spacing, memory):
    """CPML curl(H), with zero placeholders on the tangential PEC edges."""
    hx, hy, hz = magnetic
    dx, dy, dz = spacing
    nx, ny, nz = hx.shape[0]-1, hy.shape[1]-1, hz.shape[2]-1
    cx = np.zeros((nx, ny+1, nz+1))
    cy = np.zeros((nx+1, ny, nz+1))
    cz = np.zeros((nx+1, ny+1, nz))
    first = filter_derivative(np.diff(hz[:, :, 1:-1], axis=1)/dy, memory[0][0])
    second = filter_derivative(np.diff(hy[:, 1:-1, :], axis=2)/dz, memory[0][1])
    cx[:, 1:-1, 1:-1] = first-second
    first = filter_derivative(np.diff(hx[1:-1, :, :], axis=2)/dz, memory[1][0])
    second = filter_derivative(np.diff(hz[:, :, 1:-1], axis=0)/dx, memory[1][1])
    cy[1:-1, :, 1:-1] = first-second
    first = filter_derivative(np.diff(hy[:, 1:-1, :], axis=0)/dx, memory[2][0])
    second = filter_derivative(np.diff(hx[1:-1, :, :], axis=1)/dy, memory[2][1])
    cz[1:-1, 1:-1, :] = first-second
    return cx, cy, cz
