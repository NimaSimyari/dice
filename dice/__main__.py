"""Command-line entry point for the dice simulation."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from .export import write_batches, write_face_summary, write_rolls, write_run_summary
from .plots import (
    plot_batch_means,
    plot_counts,
    plot_cumulative_distribution,
    plot_face_batch_distributions,
    plot_probabilities,
    plot_running_mean,
    plot_running_probabilities,
)
from .simulation import BATCH_SIZE, DEFAULT_SEED, ROLL_COUNT, roll_die, split_batches, summarize_faces


def _generate_report(seed: int, output: Path) -> None:
    rolls = roll_die(ROLL_COUNT, seed)
    faces = summarize_faces(rolls)
    batches = split_batches(rolls)
    output.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix=".dice-", dir=output) as temporary:
        staging = Path(temporary)
        data = staging / "data"
        figures = staging / "figures"
        data.mkdir()
        figures.mkdir()

        write_rolls(data / "rolls.csv", rolls)
        write_face_summary(data / "face_summary.csv", faces)
        write_batches(data / "batch_summary.csv", batches)
        write_run_summary(data / "run_summary.json", rolls, seed, BATCH_SIZE)

        plot_counts(figures, faces)
        plot_probabilities(figures, faces)
        plot_cumulative_distribution(figures, faces)
        plot_running_mean(figures, rolls)
        plot_running_probabilities(figures, rolls)
        plot_batch_means(figures, batches)
        plot_face_batch_distributions(figures, batches)

        for folder in (data, figures):
            destination = output / folder.name
            destination.mkdir(exist_ok=True)
            for artifact in folder.iterdir():
                artifact.replace(destination / artifact.name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate 10,000 rolls of a fair six-sided die.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed (default: %(default)s)")
    parser.add_argument(
        "--output", type=Path, default=Path("results"), help="Output directory (default: %(default)s)",
    )
    arguments = parser.parse_args()
    _generate_report(arguments.seed, arguments.output)
    print(f"Simulated {ROLL_COUNT:,} rolls with seed {arguments.seed}.")
    print(f"Data and figures: {arguments.output.resolve()}")


if __name__ == "__main__":
    main()
