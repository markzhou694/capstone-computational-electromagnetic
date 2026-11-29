"""FFT of g(t) = fdtd_3d.current_waveform(t), without running FDTD.

Run this file to save current_spectrum.png. Edit g(t) in fdtd_3d.py.
Time uses solver units; frequency is cycles per time unit, not Hz or GHz.

For J(x,t) = F(x)*g(t), the time Fourier transform is
    J_hat(x,f) = F(x) * integral g(t)*exp(-2*pi*i*f*t) dt = F(x)*g_hat(f).
Thus we transform g(t) directly, without a spatial point or direction.
This describes the current's spectral shape when J is separable as above.
"""

import numpy as np
from yee_solver import sample_material
from plot_fields import save_current_spectrum


DT = 0.0001       # FFT sampling interval only; independent of the FDTD timestep.
END_TIME = None   # None uses fdtd_3d.T_END; increase to include the full pulse.
F_MAX = 30.0      # Plot up to this frequency; None displays the full spectrum.
ZERO_PADDING = 16  # Densifies plotted frequencies; does not improve resolution.
ENERGY_FRACTION = 0.99  # Retain 99.99% of the resolved signal's spectral energy.

# Grid-spacing estimate: local material speeds, cubic Yee grid, axis propagation.
PHASE_TOL_DEG =1.0          # Allowed accumulated phase error, in degrees.
PROPAGATION_DISTANCE = 0.325  # Travel inside FDTD to the extraction surface.
# Speeds come from epsilon/mu samples; CFL comes from fdtd_3d, not FFT's DT.


def current_spectrum(dt=DT, end_time=None, waveform_function=None):
    """Return times (N,), waveform (N,), frequency (K,), spectrum (K,).

    Sample g(t) over [0, end_time); None uses fdtd_3d.T_END.
    waveform_function(t) returns scalar g(t); None uses fdtd_3d.current_waveform.
    Explicit arguments let fdtd_3d reuse this without importing itself again.
    spectrum is complex and has units g*time, without the spatial factor F.

    spectrum[k] = dt * sum_n waveform[n] * exp(-2*pi*i*frequency[k]*times[n]).
    This approximates the finite-record Fourier transform: no factor of two,
    mean removal or extra window. N=ceil(end_time/dt), K=ZERO_PADDING*N//2+1.
    Resolution scale is 1/(N*dt); Nyquist frequency is 1/(2*dt).
    """
    if end_time is None or waveform_function is None:
        import fdtd_3d
        if end_time is None:
            end_time = fdtd_3d.T_END
        if waveform_function is None:
            waveform_function = fdtd_3d.current_waveform
    if not np.isfinite([dt, end_time]).all() or not 0 < dt < end_time:
        raise ValueError("Require finite 0 < dt < end_time.")

    samples = int(np.ceil(end_time / dt))
    times = np.arange(samples) * dt
    waveform = np.empty(samples)
    for n, time in enumerate(times):
        waveform[n] = waveform_function(time)
    if not np.isfinite(waveform).all():
        raise ValueError("current_waveform returned nonfinite values.")

    # Transform signed g(t); retain nonnegative frequencies without doubling.
    fft_size = ZERO_PADDING * samples
    frequency = np.fft.rfftfreq(fft_size, d=dt)
    spectrum = dt * np.fft.rfft(waveform, n=fft_size)
    return times, waveform, frequency, spectrum


def energy_cutoff(frequency, spectrum, fraction=ENERGY_FRACTION):
    """Return cutoff frequency and cumulative energy fractions, shape (K,).

    C(f) = integral_0^f |g_hat(nu)|^2 dnu / integral_0^f_last |g_hat(nu)|^2 dnu.
    Use trapezoidal integration and the first frequency node with C >= fraction.
    For real g, the negative-frequency contribution cancels in this ratio.
    The denominator covers the computed band, independent of the plot limit.
    It approximates the full signal only if sampling and record length suffice.
    A zero signal returns (None, None): its relative energy is undefined.
    """
    frequency = np.asarray(frequency, dtype=float)
    spectrum = np.asarray(spectrum)
    if (frequency.ndim != 1 or len(frequency) < 2
            or spectrum.shape != frequency.shape
            or not np.isfinite(frequency).all() or not np.isfinite(spectrum).all()
            or frequency[0] != 0 or np.any(np.diff(frequency) <= 0)):
        raise ValueError("Require matching finite 1D arrays and increasing frequencies from zero.")
    if not np.isfinite(fraction) or not 0 < fraction <= 1:
        raise ValueError("Energy fraction must be in (0, 1].")

    magnitude = np.abs(spectrum)
    peak = magnitude.max()
    if peak == 0:
        return None, None
    # Scaling cancels in the ratio and avoids squaring large/small amplitudes.
    density = (magnitude / peak)**2
    interval_energy = 0.5 * (density[:-1] + density[1:]) * np.diff(frequency)
    cumulative_energy = np.concatenate(([0.0], np.cumsum(interval_energy)))
    retained = cumulative_energy / cumulative_energy[-1]
    index = np.searchsorted(retained, fraction)
    return float(frequency[index]), retained


def material_speed_bounds(epsilon, mu, bounds, cells):
    """Return conservative (c_min, c_max) from the current Yee material grids.

    epsilon/mu are positive scalars or functions of x,y,z; bounds is (3,2),
    cells is three integer cell counts. Use epsilon on E edges, mu on H faces,
    over the full box, matching the solver's material sampling and CFL bound.

    c_min = 1/sqrt(max(epsilon)*max(mu)); c_max = 1/sqrt(min(epsilon)*min(mu)).
    Separate extrema need not occur together, so these are bounds, not exact
    extrema of the pointwise speed. Features between samples may be missed.
    No time stepping, field allocation or PML conductivity is involved.
    """
    bounds = np.asarray(bounds, dtype=float)
    if (bounds.shape != (3, 2) or not np.isfinite(bounds).all()
            or np.any(bounds[:, 1] <= bounds[:, 0])):
        raise ValueError("bounds must be three finite increasing intervals.")
    if len(cells) != 3 or any(not isinstance(n, (int, np.integer)) or n < 2 for n in cells):
        raise ValueError("cells must contain three integers >= 2.")
    nodes, centers = [], []
    for (low, high), count in zip(bounds, cells):
        q = np.linspace(low, high, count + 1)
        nodes.append(q)
        centers.append((q[:-1] + q[1:]) / 2)
    x, y, z = nodes
    xc, yc, zc = centers
    e_coordinates = (
        np.meshgrid(xc, y, z, indexing="ij", sparse=True),
        np.meshgrid(x, yc, z, indexing="ij", sparse=True),
        np.meshgrid(x, y, zc, indexing="ij", sparse=True),
    )
    h_coordinates = (
        np.meshgrid(x, yc, zc, indexing="ij", sparse=True),
        np.meshgrid(xc, y, zc, indexing="ij", sparse=True),
        np.meshgrid(xc, yc, z, indexing="ij", sparse=True),
    )
    epsilon_fields = sample_material(epsilon, e_coordinates, "epsilon")
    mu_fields = sample_material(mu, h_coordinates, "mu")
    epsilon_min = min(float(a.min()) for a in epsilon_fields)
    epsilon_max = max(float(a.max()) for a in epsilon_fields)
    mu_min = min(float(a.min()) for a in mu_fields)
    mu_max = max(float(a.max()) for a in mu_fields)
    c_min = 1 / np.sqrt(epsilon_max * mu_max)
    c_max = 1 / np.sqrt(epsilon_min * mu_min)
    return c_min, c_max


def estimate_grid_spacing(f_max, phase_tol_deg, distance, c_min, c_max, cfl):
    """Estimate the largest h from leading-order Yee phase dispersion.

    Inputs: f_max in cycles/time, phase_tol_deg in degrees, distance in length,
    c_min/c_max in length/time and cfl as the fraction of the 3D CFL limit.
    Returns h in solver length units. Uses the slowest material for wavelength
    and the fastest for dt = cfl*h/(c_max*sqrt(3)). Axis propagation uses
    sum(d_i^4)=1, the largest leading-order directional factor.

    lambda_min = c_min/f_max; S^2 = (c_min/c_max)^2 * cfl^2/3
    |delta_phi| ~= pi^3/3 * (1-S^2) * (distance/lambda_min) * (h/lambda_min)^2.

    This applies local homogeneous dispersion over the entire distance using
    the slow speed bound. It is not a global heterogeneous-medium theorem or
    an exact phase-error bound. It does
    not include source/interface resolution, PML error or interpolation error.
    """
    values = np.asarray([f_max, phase_tol_deg, distance, c_min, c_max, cfl], dtype=float)
    if not np.isfinite(values).all() or np.any(values <= 0) or cfl > 1 or c_min > c_max:
        raise ValueError("Require positive finite inputs, c_min <= c_max and 0 < cfl <= 1.")
    wavelength = c_min / f_max
    phase_tolerance = np.deg2rad(phase_tol_deg)
    dispersion_factor = 1 - (c_min / c_max)**2 * cfl**2 / 3
    h = wavelength * np.sqrt(
        3 * phase_tolerance / (np.pi**3 * dispersion_factor * (distance / wavelength))
    )
    return float(h)


def main():
    """Compute the source spectrum, estimate h, print results and save a PNG."""
    import fdtd_3d
    times, waveform, frequency, spectrum = current_spectrum(DT, END_TIME)
    cutoff, retained = energy_cutoff(frequency, spectrum, ENERGY_FRACTION)
    path = save_current_spectrum(
        times, waveform, frequency, spectrum, f_max=F_MAX,
        energy_fraction=retained, cutoff_frequency=cutoff, energy_target=ENERGY_FRACTION,
    )
    record_length = len(times) * DT
    print(f"g(t) = fdtd_3d.current_waveform(t); {len(times)} samples, dt={DT:g}")
    print(f"Record length={record_length:g}; resolution scale 1/T={1/record_length:.6g}")
    print(f"Frequency: cycles per solver time unit; Nyquist={0.5/DT:g}")
    magnitude = np.abs(spectrum)
    if magnitude.max() == 0:
        print("g(t): zero signal; relative-energy cutoff is undefined")
    else:
        peak = frequency[np.argmax(magnitude)]
        print(f"g(t): FFT magnitude peak near f={peak:.6g}")
        index = np.searchsorted(frequency, cutoff)
        print(f"{100 * ENERGY_FRACTION:g}% energy cutoff: f_max={cutoff:.6g}; "
              f"retained={retained[index]:.4%}")
        print("Energy integral uses the full computed band, not F_MAX. "
              "Reduce DT to check sampling convergence.")
        settings = fdtd_3d.get_simulation_settings()
        c_min, c_max = material_speed_bounds(
            settings["epsilon"], settings["mu"], settings["bounds"], settings["cells"],
        )
        h = estimate_grid_spacing(cutoff, PHASE_TOL_DEG, PROPAGATION_DISTANCE,
                                  c_min, c_max, settings["cfl"])
        print(f"Phase settings: tolerance={PHASE_TOL_DEG:g} deg, "
              f"distance={PROPAGATION_DISTANCE:g}, CFL={settings['cfl']:g}")
        print(f"Sampled material speed bounds: c_min={c_min:.6g}, c_max={c_max:.6g}")
        print(f"Shortest retained wavelength={c_min / cutoff:.6g}")
        print(f"Estimated grid spacing: h <= {h:.8g} [length unit] "
              "(leading-order phase criterion)")
        print("Speed bounds use the current grid; unresolved material features may be missed.")
    if record_length < fdtd_3d.CUSTOM_DURATION:
        print("Record ends before CUSTOM_DURATION; increase END_TIME for the full pulse.")
    print(f"Saved: {path}")
    return times, waveform, frequency, spectrum


if __name__ == "__main__":
    main()
