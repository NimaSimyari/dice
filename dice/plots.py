"""Render publication-ready PNG figures for the simulation."""

from collections import Counter
from collections.abc import Sequence
from itertools import accumulate
from math import ceil, floor, sqrt
from pathlib import Path
from statistics import mean

from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, MultipleLocator, PercentFormatter, StrMethodFormatter

from .simulation import (
    FACES,
    FAIR_MEAN,
    FAIR_PROBABILITY,
    FaceSummary,
    count_faces,
    fair_face_batch_distribution,
    running_face_probabilities,
    running_means,
)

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
    axes.bar_label(bars, fmt="{:,.0f}", label_type="center", color="white", fontweight="bold")
    axes.set_xticks(FACES)
    axes.set_ylim(0, max(*counts, expected_count) * 1.24)
    axes.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes.legend(loc="upper right", frameon=False, ncol=2)
    _save(figure, directory, "01-face-counts.png")


def plot_probabilities(directory: Path, faces: Sequence[FaceSummary]) -> None:
    figure, axes = _chart("Observed probability by die face", "Die face", "Probability")
    probabilities = [face.probability for face in faces]
    lower_errors = [face.probability - face.interval_low for face in faces]
    upper_errors = [face.interval_high - face.probability for face in faces]
    axes.errorbar(
        FACES, probabilities, yerr=(lower_errors, upper_errors), fmt="o", capsize=5,
        color=OBSERVED, label="Observed with 95% Wilson interval",
    )
    axes.axhline(FAIR_PROBABILITY, color=EXPECTED, linestyle="--", label="Fair die (1/6)")
    axes.set_xticks(FACES)
    axes.set_xlim(0.5, 6.5)
    axes.yaxis.set_major_formatter(PercentFormatter(1, decimals=1))
    axes.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), frameon=False, ncol=2)
    _save(figure, directory, "02-face-probabilities.png")


def plot_cumulative_distribution(directory: Path, faces: Sequence[FaceSummary]) -> None:
    figure, axes = _chart("Cumulative distribution of die rolls", "Die face", "Probability at or below face")
    edges = [0.5, *FACES, 6.5]
    total_rolls = sum(face.count for face in faces)
    observed = [count / total_rolls for count in accumulate(face.count for face in faces)]
    expected = [face * FAIR_PROBABILITY for face in FACES]
    axes.step(edges, [0, *observed, 1], where="post", color=OBSERVED, label="Observed")
    axes.step(edges, [0, *expected, 1], where="post", color=EXPECTED, linestyle="--", label="Fair die")
    axes.set_xticks(FACES)
    axes.set_xlim(edges[0], edges[-1])
    axes.set_ylim(-0.02, 1.04)
    axes.yaxis.set_major_formatter(PercentFormatter(1))
    axes.legend(loc="upper left", frameon=False)
    _save(figure, directory, "03-cumulative-distribution.png")


def plot_running_mean(directory: Path, rolls: Sequence[int]) -> None:
    figure, axes = _chart("How the sample mean changes with more rolls", "Roll number (log scale)", "Running mean")
    axes.plot(range(1, len(rolls) + 1), running_means(rolls), color=OBSERVED, label="Running mean")
    axes.axhline(FAIR_MEAN, color=EXPECTED, linestyle="--", label="Fair-die mean (3.5)")
    axes.set_xscale("log")
    axes.set_xlim(1, len(rolls))
    axes.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes.legend(loc="upper right", frameon=False)
    _save(figure, directory, "04-running-mean.png")


def plot_running_probabilities(directory: Path, rolls: Sequence[int]) -> None:
    figure, axes = _chart(
        "How face probabilities change with more rolls", "Roll number (log scale)", "Running probability",
    )
    first_roll = 100
    roll_numbers = range(first_roll, len(rolls) + 1)
    probabilities = running_face_probabilities(rolls)
    for (face, series), color in zip(probabilities.items(), FACE_COLORS):
        axes.plot(roll_numbers, series[first_roll - 1 :], color=color, linewidth=1.2, label=f"Face {face}")
    axes.axhline(FAIR_PROBABILITY, color=INK, linestyle="--", label="Fair die (1/6)")
    axes.set_xscale("log")
    axes.set_xlim(first_roll, len(rolls))
    axes.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), frameon=False, ncol=4)
    _save(figure, directory, "05-running-probabilities.png")


def plot_batch_means(directory: Path, batches: Sequence[Sequence[int]]) -> None:
    size = len(batches[0])
    figure, axes = _chart(f"Distribution of means across {len(batches)} batches", f"Mean of {size} rolls", "Number of batches")
    axes.hist([mean(batch) for batch in batches], bins=14, color=OBSERVED, edgecolor="white", label="Observed")
    axes.axvline(FAIR_MEAN, color=EXPECTED, linestyle="--", label="Fair-die mean (3.5)")
    axes.yaxis.set_major_locator(MaxNLocator(integer=True))
    axes.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes.legend(loc="upper right", frameon=False)
    _save(figure, directory, "06-batch-means.png")


def plot_face_batch_distributions(directory: Path, batches: Sequence[Sequence[int]]) -> None:
    """Render one comparable plot per face using the same axes and binomial model."""
    batch_size = len(batches[0])
    batch_count = len(batches)
    batch_counts = [count_faces(batch) for batch in batches]
    histograms = {face: Counter(counts[face] for counts in batch_counts) for face in FACES}
    expected = fair_face_batch_distribution(batch_size)
    expected_mean = batch_size * FAIR_PROBABILITY
    standard_deviation = sqrt(expected_mean * (1 - FAIR_PROBABILITY))
    first_hit = min(min(map(min, histograms.values())), floor(expected_mean - 4 * standard_deviation))
    last_hit = max(max(map(max, histograms.values())), ceil(expected_mean + 4 * standard_deviation))
    hits = range(max(0, first_hit), min(batch_size, last_hit) + 1)
    peak_observed = max(max(histogram.values()) for histogram in histograms.values()) / batch_count
    y_max = max(peak_observed, max(expected)) * 1.28

    for face, color in zip(FACES, FACE_COLORS):
        figure, axes = _chart(
            f"Face {face} across {batch_count} batches",
            f"Occurrences of face {face} in {batch_size} rolls",
            "Probability",
        )
        observed = [histograms[face][hit] / batch_count for hit in hits]
        axes.bar(hits, observed, width=0.82, color=color, label="Observed batch fraction")
        axes.plot(
            hits, [expected[hit] for hit in hits], "o", markersize=4.5, color=INK,
            markeredgecolor="white", markeredgewidth=0.6, label="Fair-die binomial",
        )
        axes.set_xlim(hits.start - 0.6, hits.stop - 0.4)
        axes.set_ylim(0, y_max)
        axes.xaxis.set_major_locator(MaxNLocator(nbins=8, integer=True))
        axes.yaxis.set_major_locator(MultipleLocator(0.05))
        axes.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        axes.legend(loc="upper right", frameon=False, ncol=2)
        _save(figure, directory, f"{face + 6:02d}-face-{face}-batch-distribution.png")
