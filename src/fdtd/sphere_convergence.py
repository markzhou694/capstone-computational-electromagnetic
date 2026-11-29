"""Compare FDTD sphere E/H with exact dipole fields as h decreases.

Run this file. It contains only convergence settings and the experiment loop;
sphere_error_analysis.py supplies the verified sampling, norms and plotting.
No PML/reference-box comparison or near-to-far reconstruction is performed.
The benchmark uses a point dipole in a UNIFORM medium, not custom_current.
"""

from pathlib import Path
import numpy as np
import sphere_error_analysis as sphere


# ===== Edit these settings =====
RADIUS = 0.325                 # Sampling sphere; propagation distance L=RADIUS.
PHASE_TOL_DEG = 10       # None uses freq.PHASE_TOL_DEG; or set e.g. 3.0.
INITIAL_N = 24                 # Minimum cell count; configure_grid chooses N0.
REFINEMENT_FACTORS = (1.0, 1.125, 1.25, 1.375, 1.5, 1.625, 1.75)
N_THETA, N_PHI = 24, 48        # Sphere points, fixed across the FDTD grids.
EPSILON, MU = 1.0, 1.0         # Uniform material for the analytic reference.
BOX_HALF_WIDTH = 1.0
PML_LENGTH = 0.4
CFL = 0.95
T_END = 2.0                    # Covers the unit-duration pulse and travel to R.
OUTPUT_DIR = Path(__file__).resolve().parents[1]/"outputs"/"sphere_verification"


def main():
    """Choose h from phase tolerance, refine it, then save errors and orders.

    lambda=c/f_max; S=CFL/sqrt(3); phi_tol=radians(PHASE_TOL_DEG).
    h_limit=lambda*sqrt(3*phi_tol*lambda/(pi^3*(1-S^2)*RADIUS)).
    N0=max(INITIAL_N,ceil(2*BOX_HALF_WIDTH/h_limit)).
    For each factor a: N=2*ceil(a*N0/2), actual h=2*BOX_HALF_WIDTH/N.
    Round UP to even N to preserve centered-source Yee-grid alignment.
    Measured order p=log(error_previous/error)/log(h_previous/h).
    The backend FFTs the dipole CURRENT p_dot(t) to obtain f_max.
    """
    # Pass this file's settings to the shared sphere benchmark.
    sphere.RADIUS = RADIUS
    sphere.PHASE_TOL_DEG = PHASE_TOL_DEG
    sphere.INITIAL_N = INITIAL_N
    sphere.N_THETA, sphere.N_PHI = N_THETA, N_PHI
    sphere.EPSILON, sphere.MU = EPSILON, MU
    sphere.BOX_HALF_WIDTH = BOX_HALF_WIDTH
    sphere.PML_LENGTH = PML_LENGTH
    sphere.CFL = CFL
    sphere.T_END = T_END

    # 1. Use the SAME configure_grid algorithm as fdtd_3d, with L=RADIUS.
    plan = sphere.configure_grid()
    factors = np.asarray(REFINEMENT_FACTORS, dtype=float)
    if factors.ndim!=1 or factors.size==0 or not np.isfinite(factors).all() or np.any(factors<1):
        raise ValueError("Use a nonempty sequence of finite refinement factors >=1.")
    counts = np.array([sphere.even_grid_count(plan['cells'][0], factor) for factor in factors])
    if np.any(np.diff(counts)<=0):
        raise ValueError("Use increasing refinement factors >=1 giving distinct EVEN grids.")
    print("Even grid counts (rounded up):", counts.tolist(), flush=True)

    # 2. Each solve samples E/H on the same sphere and compares with exact fields.
    results = []
    for factor in factors:
        result = sphere.run_check(plan, refinement=factor)
        results.append(result)
        errors = [result['relative_time_l2_'+label] for label in ('E','H','Et','Ht')]
        print(f"N={result['grid_n']}: errors [E,H,E_tan,H_tan] (%) =", 100*np.asarray(errors))
        if len(results)>1:
            print("Adjacent orders [E,H,E_tan,H_tan] =", sphere.convergence_table(results)[-1,7:])

    # 3. Save sphere error curves, convergence plot and CSV/NPZ data.
    for path in sphere.save_results(results, OUTPUT_DIR):
        print("Saved:", path)
    return results


if __name__ == "__main__":
    main()
