import csv
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from statistics import mean


class ReportTests(unittest.TestCase):
    def test_command_writes_consistent_data_and_twelve_figures(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "sample"
            command = [sys.executable, "-m", "dice", "--seed", "2026", "--output", str(output)]
            completed = subprocess.run(command, check=True, capture_output=True, text=True)
            self.assertIn("10,000 rolls with seed 2026", completed.stdout)

            data = output / "data"
            with (data / "rolls.csv").open(newline="", encoding="utf-8") as file:
                rolls = list(csv.DictReader(file))
            with (data / "face_summary.csv").open(newline="", encoding="utf-8") as file:
                faces = list(csv.DictReader(file))
            with (data / "batch_summary.csv").open(newline="", encoding="utf-8") as file:
                batches = list(csv.DictReader(file))
            summary = json.loads((data / "run_summary.json").read_text(encoding="utf-8"))

            self.assertEqual(len(rolls), 10_000)
            self.assertEqual(len(faces), 6)
            self.assertEqual(len(batches), 100)
            self.assertEqual([int(row["roll"]) for row in rolls], list(range(1, 10_001)))
            observed = [int(row["face"]) for row in rolls]
            counts = {int(row["face"]): int(row["observed_count"]) for row in faces}
            self.assertEqual(counts, Counter(observed))
            self.assertEqual(summary["seed"], 2026)
            self.assertEqual(summary["sample_mean"], mean(observed))

            for index, batch in enumerate(batches):
                start = index * 100
                self.assertEqual(int(batch["first_roll"]), start + 1)
                self.assertEqual(int(batch["last_roll"]), start + 100)
                batch_counts = Counter(observed[start : start + 100])
                for face in counts:
                    self.assertEqual(int(batch[f"face_{face}"]), batch_counts[face])

            figures = sorted((output / "figures").glob("*.png"))
            self.assertEqual([int(path.name[:2]) for path in figures], list(range(1, 13)))
            for face, path in enumerate(figures[6:], start=1):
                self.assertTrue(path.name.endswith(f"face-{face}-batch-distribution.png"))
            for figure in figures:
                self.assertGreater(figure.stat().st_size, 1_000)
                with figure.open("rb") as file:
                    self.assertEqual(file.read(8), b"\x89PNG\r\n\x1a\n")
