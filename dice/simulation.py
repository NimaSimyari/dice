"""Generate independent rolls and compute their descriptive statistics."""

import random
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import accumulate
from math import comb, sqrt
from statistics import NormalDist

FACES = (1, 2, 3, 4, 5, 6)
ROLL_COUNT = 10_000
BATCH_SIZE = 100
DEFAULT_SEED = 42
FAIR_PROBABILITY = 1 / len(FACES)
FAIR_MEAN = sum(FACES) / len(FACES)


@dataclass(frozen=True)
class FaceSummary:
    face: int
    count: int
    probability: float
    expected_count: float
    interval_low: float
    interval_high: float


def roll_die(roll_count: int = ROLL_COUNT, seed: int = DEFAULT_SEED) -> list[int]:
    """Return rolls from a dedicated pseudorandom number generator."""
    generator = random.Random(seed)
    return [generator.choice(FACES) for _ in range(roll_count)]


def count_faces(rolls: Iterable[int]) -> dict[int, int]:
    """Count every face, including faces that never appear."""
    counts = Counter(rolls)
    return {face: counts[face] for face in FACES}


def split_batches(rolls: Sequence[int], batch_size: int = BATCH_SIZE) -> list[Sequence[int]]:
    """Divide the rolls into consecutive, equally sized batches."""
    if batch_size <= 0 or len(rolls) % batch_size:
        raise ValueError("The batch size must be positive and divide the roll count.")
    return [rolls[start : start + batch_size] for start in range(0, len(rolls), batch_size)]


def running_means(rolls: Iterable[int]) -> list[float]:
    """Calculate the sample mean after each roll."""
    return [total / index for index, total in enumerate(accumulate(rolls), start=1)]


def running_face_probabilities(rolls: Iterable[int]) -> dict[int, list[float]]:
    """Calculate the observed proportion of each face after each roll."""
    counts = Counter()
    probabilities = {face: [] for face in FACES}
    for index, roll in enumerate(rolls, start=1):
        counts[roll] += 1
        for face, series in probabilities.items():
            series.append(counts[face] / index)
    return probabilities


def wilson_interval(count: int, trials: int) -> tuple[float, float]:
    """Return a two-sided 95% Wilson score interval for a proportion."""
    proportion = count / trials
    z = NormalDist().inv_cdf(0.975)
    adjustment = z**2 / trials
    center = (proportion + adjustment / 2) / (1 + adjustment)
    margin = z * sqrt((proportion * (1 - proportion) + adjustment / 4) / trials)
    margin /= 1 + adjustment
    return max(0.0, center - margin), min(1.0, center + margin)


def summarize_faces(rolls: Sequence[int]) -> list[FaceSummary]:
    """Compare observed counts and proportions with the fair-die model."""
    trials = len(rolls)
    if not trials:
        raise ValueError("At least one roll is required to summarize the faces.")
    expected_count = trials * FAIR_PROBABILITY
    return [
        FaceSummary(face, count, count / trials, expected_count, *wilson_interval(count, trials))
        for face, count in count_faces(rolls).items()
    ]


def fair_face_batch_distribution(batch_size: int) -> list[float]:
    """Return the binomial probabilities for 0 through batch_size hits."""
    return [
        comb(batch_size, hits)
        * FAIR_PROBABILITY**hits
        * (1 - FAIR_PROBABILITY) ** (batch_size - hits)
        for hits in range(batch_size + 1)
    ]
