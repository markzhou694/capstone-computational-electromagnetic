"""Shared MATLAB-style axes and LaTeX math; no numerical data transformations.

Uses bundled STIX fonts and Matplotlib MathText, not an external TeX process.
Write mathematical labels as raw strings with $...$.
"""
from functools import wraps
from pathlib import Path

# MATLAB color order, paired with line styles and markers.
COLORS = ('#0072BD', '#D95319', '#77AC30', '#7E2F8E')
FIELD_LABELS = (r'$\mathbf{E}$', r'$\mathbf{H}$', r'$\mathbf{E}_t$', r'$\mathbf{H}_t$')
SCIENTIFIC_STYLE = {
    'font.family': 'sans-serif', 'font.sans-serif': ['Helvetica', 'DejaVu Sans'],
    'font.size': 12,
    'mathtext.fontset': 'stix', 'axes.titlesize': 14,
    'axes.labelsize': 12, 'figure.titlesize': 17,
    'figure.facecolor': 'white', 'axes.facecolor': 'white',
    'savefig.facecolor': 'white', 'text.color': '#202B35',
    'axes.labelcolor': '#202B35', 'xtick.color': '#36434F',
    'ytick.color': '#36434F', 'axes.edgecolor': '#262626',
    'axes.spines.top': True, 'axes.spines.right': True,
    'axes.spines.bottom': True, 'axes.spines.left': True,
    'axes.linewidth': .8, 'axes.axisbelow': True,
    'grid.color': '#C9D1D9', 'grid.alpha': .45, 'grid.linewidth': .6,
    'lines.linewidth': 2., 'lines.markersize': 6,
    'legend.frameon': False, 'legend.fontsize': 10,
    'xtick.labelsize': 11, 'ytick.labelsize': 11,
    'xtick.direction': 'in', 'ytick.direction': 'in',
    'xtick.top': True, 'ytick.right': True,
    'axes.formatter.use_mathtext': True,
    'pdf.fonttype': 42, 'ps.fonttype': 42,
    'savefig.dpi': 300,
}


def scientific_plot(function):
    """Apply style locally; restore the caller's rcParams on return/error."""
    @wraps(function)
    def styled(*args, **kwargs):
        import matplotlib.pyplot as plt
        from cycler import cycler
        with plt.rc_context(SCIENTIFIC_STYLE):
            plt.rcParams['axes.prop_cycle'] = cycler(color=COLORS)
            return function(*args, **kwargs)
    return styled


def material_label(data=None):
    """Describe saved permittivity, never substitute current module settings.

    Prefer a persisted material_note. Otherwise report native-grid sampled
    extrema or a uniform scalar. Missing historical metadata stays explicit.
    """
    import numpy as np
    if data is None:
        return r'$\varepsilon(\mathbf{x})$: not recorded'
    if isinstance(data, str):
        return data
    if 'material_note' in data:
        # Format legacy captions without changing their recorded values.
        import re
        note = str(np.asarray(data['material_note']).item())
        return re.sub(r'exterior epsilon=([0-9.eE+\-]+)',
                      lambda m: rf'exterior $\varepsilon_b={m.group(1)}$', note)
    if 'epsilon_fields' in data:
        arrays = data['epsilon_fields']
        low = min(float(np.min(a)) for a in arrays)
        high = max(float(np.max(a)) for a in arrays)
        if low == high:
            return rf'$\varepsilon(\mathbf{{x}})={low:g}$ (uniform on sampled grid)'
        return (rf'$\varepsilon(\mathbf{{x}})$: spatially varying; '
                rf'sampled range $[{low:g}, {high:g}]$')
    value = data.get('epsilon')
    if value is not None and not callable(value) and np.ndim(value) == 0:
        return rf'$\varepsilon={float(value):g}$ (recorded medium)'
    return r'$\varepsilon(\mathbf{x})$: not recorded'


def annotate_material(figure, data=None):
    """Put a small parameter caption below the axes; included by tight export."""
    note = material_label(data)
    artist = getattr(figure, '_material_caption', None)
    if artist is None:
        artist = figure.text(.5, -.025, note, ha='center', va='top', fontsize=10)
        figure._material_caption = artist
    else:
        artist.set_text(note)


def sphere_sampling_label(data, *, show_total=True):
    """Format recorded angular sample counts for plot titles or legends."""
    if "n_theta" not in data or "n_phi" not in data:
        return ""
    n_theta = int(data["n_theta"])
    n_phi = int(data["n_phi"])
    label = rf"Sphere $N_\theta\times N_\phi={n_theta}\times{n_phi}$"
    if show_total:
        label += f" ({n_theta*n_phi:,} points)"
    return label


def boundary_label(data=None):
    """Read CPML/PML/PEC from results or archives, never current run settings.

    Older absorbing-layer records without a method used the original PML.
    A method string is also accepted for plots supplied with raw arrays.
    """
    import numpy as np
    if data is None:
        return "Boundary not recorded"
    if isinstance(data, str):
        method = data
    elif 'pml' in data:
        method = data['pml'].get('type', 'pml')
    elif 'pml_type' in data:
        method = np.asarray(data['pml_type']).item()
    elif 'pml_cells' in data or 'pml_length' in data:
        thickness = data.get('pml_cells', data.get('pml_length'))
        method = 'pml' if np.any(np.asarray(thickness) > 0) else 'pec'
    else:
        return "Boundary not recorded"
    method = str(method).lower()
    if method not in ('pml', 'cpml', 'pec'):
        raise ValueError(f"Unknown recorded boundary method: {method}")
    return method.upper()


def save_figure(figure, path, *, material=None, show_material=True):
    """Save a 300-dpi PNG and a vector PDF with matching stems; return paths."""
    if show_material:
        annotate_material(figure, material)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    png, pdf = path.with_suffix('.png'), path.with_suffix('.pdf')
    figure.savefig(png, dpi=300, bbox_inches='tight', facecolor='white')
    figure.savefig(pdf, bbox_inches='tight', facecolor='white')
    return png, pdf
