"""Write simulation data as CSV and JSON files."""

import csv
from collections.abc import Sequence
from pathlib import Path

from .simulation import FAIR_PROBABILITY, FaceSummary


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
