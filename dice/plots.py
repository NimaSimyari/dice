"""Render publication-ready PNG figures for the simulation."""

from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

OBSERVED = "#126b7c"
EXPECTED = "#994219"
INK = "#263549"
GRID = "#dce5eb"
FACE_COLORS = ("#126b7c", "#a14b1e", "#535aa3", "#3b754d", "#943f69", "#75620c")


def _chart(title: str, x_label: str, y_label: str):
    figure = Figure(figsize=(8, 4.8), layout="constrained", facecolor="white")
    axes = figure.subplots()
    axes.set_title(title, loc="left", fontsize=17, fontweight="bold", color=INK, pad=15)
    axes.set_xlabel(x_label, color=INK, labelpad=8)
    axes.set_ylabel(y_label, color=INK, labelpad=8)
    axes.tick_params(colors=INK, length=0, pad=5)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.spines["bottom"].set_color(GRID)
    axes.grid(axis="y", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    return figure, axes


def _save(figure: Figure, directory: Path, name: str) -> None:
    figure.savefig(directory / name, backend="agg", dpi=160)
    figure.clear()
