"""Generate independent rolls and compute their descriptive statistics."""

import random
from collections import Counter
from collections.abc import Iterable

FACES = (1, 2, 3, 4, 5, 6)
ROLL_COUNT = 10_000
BATCH_SIZE = 100
DEFAULT_SEED = 42
FAIR_PROBABILITY = 1 / len(FACES)
FAIR_MEAN = sum(FACES) / len(FACES)


def roll_die(roll_count: int = ROLL_COUNT, seed: int = DEFAULT_SEED) -> list[int]:
    """Return rolls from a dedicated pseudorandom number generator."""
    generator = random.Random(seed)
    return [generator.choice(FACES) for _ in range(roll_count)]


def count_faces(rolls: Iterable[int]) -> dict[int, int]:
    """Count every face, including faces that never appear."""
    counts = Counter(rolls)
    return {face: counts[face] for face in FACES}
