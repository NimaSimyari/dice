"""Write simulation data as CSV and JSON files."""

import csv
import json
from collections.abc import Sequence
from pathlib import Path
from statistics import mean, median, pstdev, stdev

from .simulation import FACES, FAIR_MEAN, FAIR_PROBABILITY, FaceSummary, count_faces


def write_rolls(path: Path, rolls: Sequence[int]) -> None:
    """Export one row per roll in simulation order."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("roll", "face"))
        writer.writerows(enumerate(rolls, start=1))


def write_face_summary(path: Path, faces: Sequence[FaceSummary]) -> None:
    """Export counts, probabilities, and pointwise 95% Wilson intervals."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow((
            "face", "observed_count", "expected_count", "observed_probability",
            "expected_probability", "wilson_95_low", "wilson_95_high",
        ))
        for face in faces:
            writer.writerow((
                face.face, face.count, f"{face.expected_count:.6f}", f"{face.probability:.6f}",
                f"{FAIR_PROBABILITY:.6f}", f"{face.interval_low:.6f}", f"{face.interval_high:.6f}",
            ))


def write_batches(path: Path, batches: Sequence[Sequence[int]]) -> None:
    """Export each batch's roll range, mean, and per-face counts."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow((
            "batch", "first_roll", "last_roll", "mean", *(f"face_{face}" for face in FACES),
        ))
        first_roll = 1
        for number, batch in enumerate(batches, start=1):
            last_roll = first_roll + len(batch) - 1
            counts = count_faces(batch)
            writer.writerow((number, first_roll, last_roll, f"{mean(batch):.6f}", *counts.values()))
            first_roll = last_roll + 1


def write_run_summary(path: Path, rolls: Sequence[int], seed: int, batch_size: int) -> None:
    """Export the run parameters and descriptive statistics."""
    summary = {
        "seed": seed,
        "roll_count": len(rolls),
        "batch_size": batch_size,
        "batch_count": len(rolls) // batch_size,
        "sample_mean": mean(rolls),
        "sample_median": median(rolls),
        "sample_standard_deviation": stdev(rolls),
        "fair_die_mean": FAIR_MEAN,
        "fair_die_standard_deviation": pstdev(FACES),
    }
    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
