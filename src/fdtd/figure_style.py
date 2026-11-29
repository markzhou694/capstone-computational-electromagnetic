"""Shared Matplotlib presentation style; no numerical data transformations."""
from functools import wraps
from pathlib import Path

# Blue / vermilion / teal / purple: pair with markers or line styles.
COLORS = ('#0072B2', '#D55E00', '#00856A', '#8C5AA8')
FIELD_LABELS = (r'$\mathbf{E}$', r'$\mathbf{H}$', r'$\mathbf{E}_t$', r'$\mathbf{H}_t$')
SCIENTIFIC_STYLE = {
    'font.family': 'DejaVu Sans', 'font.size': 12,
    'mathtext.fontset': 'dejavusans', 'axes.titlesize': 14,
    'axes.labelsize': 12, 'figure.titlesize': 17,
    'figure.facecolor': 'white', 'axes.facecolor': 'white',
    'savefig.facecolor': 'white', 'text.color': '#202B35',
    'axes.labelcolor': '#202B35', 'xtick.color': '#36434F',
    'ytick.color': '#36434F', 'axes.edgecolor': '#73808C',
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.linewidth': .8, 'axes.axisbelow': True,
    'grid.color': '#C9D1D9', 'grid.alpha': .45, 'grid.linewidth': .6,
    'lines.linewidth': 2., 'lines.markersize': 6,
    'legend.frameon': False, 'legend.fontsize': 10,
    'xtick.labelsize': 11, 'ytick.labelsize': 11,
    'xtick.direction': 'out', 'ytick.direction': 'out',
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


def save_figure(figure, path):
    """Save a 300-dpi PNG and a vector PDF with matching stems; return paths."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    png, pdf = path.with_suffix('.png'), path.with_suffix('.pdf')
    figure.savefig(png, dpi=300, bbox_inches='tight', facecolor='white')
    figure.savefig(pdf, bbox_inches='tight', facecolor='white')
    return png, pdf
