"""Shared figure style (validated categorical palette, thin marks, light grid).

Palette: slots 1-5 of the reference categorical theme, checked with the
dataviz validator (CVD worst adjacent dE 11.8, normal-vision 20.5). Some
slots are below 3:1 contrast on white, so every figure carries direct
value labels and every figure has a CSV table beside it.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"


def style() -> None:
    plt.rcParams.update({
        "figure.dpi": 150, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.spines.top": False, "axes.spines.right": False,
        "lines.linewidth": 2.0, "lines.markersize": 5, "legend.frameon": False,
        "text.color": TEXT,
    })


def save(fig, path_stem: str) -> list[str]:
    """Save PNG (for checking) and PDF (for LaTeX)."""
    out = []
    for ext in ("png", "pdf"):
        p = f"{path_stem}.{ext}"
        fig.savefig(p)
        out.append(p)
    plt.close(fig)
    return out
