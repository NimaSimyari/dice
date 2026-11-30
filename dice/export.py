"""Write simulation data as CSV and JSON files."""

import csv
from collections.abc import Sequence
from pathlib import Path


def write_rolls(path: Path, rolls: Sequence[int]) -> None:
    """Export one row per roll in simulation order."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("roll", "face"))
        writer.writerows(enumerate(rolls, start=1))
