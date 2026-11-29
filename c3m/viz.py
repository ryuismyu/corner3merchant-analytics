"""Chart theme shared by every Corner 3 Merchant analysis.

Charts render at 1920x1080 (16x9 in at 120 dpi) so they drop straight into a video
timeline. The base palette is fixed; the accent switches to the subject team's color.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

FONTS = Path(__file__).resolve().parent.parent / "fonts"
for f in FONTS.glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))

HEAD, BODY = "Barlow Condensed", "Barlow"
plt.rcParams["font.family"] = BODY

BG, FG, MUTED, SHADE = "#F7F5F0", "#161616", "#C4BFB5", "#EEEBE4"
TEAM_COLORS = {"LAL": "#552583", "PHI": "#006BB6", "SAS": "#161616", "OKC": "#007AC1"}

DEFAULT_MARGINS = dict(top=0.76, bottom=0.13, left=0.07, right=0.97)


class Theme:
    """Holds the accent color and header tag for one analysis."""

    def __init__(self, accent: str, tag: str, out_dir: Path):
        self.accent, self.tag, self.out = accent, tag, Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)

    def figure(self):
        fig, ax = plt.subplots(figsize=(16, 9))
        fig.patch.set_facecolor(BG)
        ax.set_facecolor(BG)
        return fig, ax

    def titles(self, fig, title: str, subtitle: str, source: str):
        fig.add_artist(plt.Rectangle((0.04, 0.938), 0.022, 0.024, color=self.accent, transform=fig.transFigure))
        fig.text(0.07, 0.95, self.tag, color=self.accent, fontsize=16, fontweight="semibold", va="center")
        fig.text(0.04, 0.885, title, color=FG, fontsize=54, fontweight="bold", fontfamily=HEAD, va="center")
        fig.text(0.04, 0.818, subtitle, color=FG, alpha=0.55, fontsize=21, va="center")
        fig.add_artist(plt.Line2D([0.04, 0.96], [0.045, 0.045], color=FG, alpha=0.25, lw=1, transform=fig.transFigure))
        fig.text(0.04, 0.022, source, color=FG, alpha=0.5, fontsize=12, va="center")
        fig.text(0.96, 0.022, "CORNER 3 MERCHANT", color=FG, fontsize=14, fontweight="bold",
                 fontfamily=HEAD, ha="right", va="center")

    def save(self, fig, name: str, margins: dict | None = None):
        plt.subplots_adjust(**(margins or DEFAULT_MARGINS))
        fig.savefig(self.out / name, dpi=120, facecolor=BG)
        plt.close(fig)
        print("saved", name)


def style_axes(ax, xlabel=None, ylabel=None):
    if xlabel:
        ax.set_xlabel(xlabel, color=FG, fontsize=16, labelpad=10)
    if ylabel:
        ax.set_ylabel(ylabel, color=FG, fontsize=16, labelpad=10)
    ax.tick_params(colors=FG, labelsize=14, length=0)
    for s in ax.spines.values():
        s.set_visible(False)


def ring_points(df, xcol, ycol, mask, rx, ry):
    """Extra 'obstacle' points in a ring around highlighted (bigger) dots, so adjustText
    keeps labels off the large markers and not just off their centers."""
    ang = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    px, py = list(df[xcol]), list(df[ycol])
    for _, r in df[mask].iterrows():
        px += list(r[xcol] + rx * np.cos(ang))
        py += list(r[ycol] + ry * np.sin(ang))
    return px, py
