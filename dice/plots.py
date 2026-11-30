"""Render publication-ready PNG figures for the simulation."""

from collections.abc import Sequence
from pathlib import Path

from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

from .simulation import FACES, FaceSummary

OBSERVED = "#126b7c"
EXPECTED = "#994219"
INK = "#263549"
GRID = "#dce5eb"
FACE_COLORS = ("#126b7c", "#a14b1e", "#535aa3", "#3b754d", "#943f69", "#75620c")


def _chart(title: str, x_label: str, y_label: str) -> tuple[Figure, Axes]:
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


def plot_counts(directory: Path, faces: Sequence[FaceSummary]) -> None:
    figure, axes = _chart("Roll count by die face", "Die face", "Number of rolls")
    counts = [face.count for face in faces]
    expected_count = faces[0].expected_count
    bars = axes.bar(FACES, counts, width=0.58, color=OBSERVED, label="Observed")
    axes.axhline(expected_count, color=EXPECTED, linestyle="--", label="Fair-die expectation")
    axes.bar_label(bars, fmt="{:,.0f}", padding=5, color=INK)
    axes.set_xticks(FACES)
    axes.set_ylim(0, max(*counts, expected_count) * 1.24)
    axes.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes.legend(loc="upper right", frameon=False, ncol=2)
    _save(figure, directory, "01-face-counts.png")
