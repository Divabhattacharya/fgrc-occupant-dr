"""MATLAB (R2014b+) default plotting look: colour order, grid, box, Helvetica-like font."""
import matplotlib as mpl
from cycler import cycler
MC = ['#0072BD', '#D95319', '#EDB120', '#7E2F8E', '#77AC30', '#4DBEEE', '#A2142F']
def setup():
    mpl.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.titlesize': 8.5, 'axes.titleweight': 'bold',
        'axes.labelsize': 8, 'axes.prop_cycle': cycler(color=MC), 'axes.grid': True,
        'grid.color': '#d0d0d0', 'grid.linewidth': .5, 'grid.linestyle': '-', 'axes.edgecolor': '#262626',
        'axes.linewidth': .6, 'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True,
        'xtick.color': '#262626', 'ytick.color': '#262626', 'legend.frameon': True, 'legend.edgecolor': '#262626',
        'legend.fancybox': False, 'legend.framealpha': 1, 'legend.fontsize': 7, 'pdf.fonttype': 42,
        'figure.dpi': 120, 'savefig.bbox': 'tight', 'lines.linewidth': 1.2, 'axes.axisbelow': True})
