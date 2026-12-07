# Dice roll simulation for general use in distribution. With Python

Simulate 10,000 independent rolls of a fair six-sided die and compare the
results with the uniform distribution. The project includes the raw rolls,
summary tables, and distribution figures.

![Bar chart showing the observed roll count for each face against the fair-die expectation](results/figures/01-face-counts.png)

## Results for seed 42

Every face has a theoretical probability of 1/6 (about 16.67%) and an
expected count of 1,666.67 in 10,000 rolls. The observed mean was **3.5408**
and the fair-die mean is **3.5**.
٫٫

| Face | Observed count | Observed percentage | Batch distribution |
| ---: | ---: | ---: | :--- |
| 1 | 1,618 | 16.18% | [Face 1](results/figures/07-face-1-batch-distribution.png) |
| 2 | 1,629 | 16.29% | [Face 2](results/figures/08-face-2-batch-distribution.png) |
| 3 | 1,647 | 16.47% | [Face 3](results/figures/09-face-3-batch-distribution.png) |
| 4 | 1,687 | 16.87% | [Face 4](results/figures/10-face-4-batch-distribution.png) |
| 5 | 1,671 | 16.71% | [Face 5](results/figures/11-face-5-batch-distribution.png) |
| 6 | 1,748 | 17.48% | [Face 6](results/figures/12-face-6-batch-distribution.png) |

The six face figures divide the roll sequence into 100 consecutive batches of
100 rolls. For each face, the bars show the fraction of batches with a given
number of occurrences. The dots show the exact binomial probabilities for
100 independent rolls with a hit probability of 1/6. All six plots use the same
axes to make comparisons easier.

## Overview figures

1. [Roll counts](results/figures/01-face-counts.png) compare observed face counts with the fair-die expectation.
2. [Face probabilities](results/figures/02-face-probabilities.png) show observed proportions with pointwise 95% Wilson intervals.
3. [Cumulative distribution](results/figures/03-cumulative-distribution.png) compares the observed and theoretical probability of rolling at or below each face.
4. [Running mean](results/figures/04-running-mean.png) tracks the sample mean across all 10,000 rolls.
5. [Running probabilities](results/figures/05-running-probabilities.png) track each face’s observed proportion from roll 100 onward.
6. [Batch means](results/figures/06-batch-means.png) show the distribution of averages across the 100 batches.

## Data files

- [rolls.csv](results/data/rolls.csv) contains one row per roll, in simulation order.
- [face_summary.csv](results/data/face_summary.csv) contains counts, expected and observed proportions, and Wilson interval bounds.
- [batch_summary.csv](results/data/batch_summary.csv) contains each batch’s roll range, mean, and face counts.
- [run_summary.json](results/data/run_summary.json) records the seed, simulation size, sample statistics, and theoretical reference values.

## Run locally

Run these commands from the repository folder using Python 3.9 or later.

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m dice
~~~

The default command regenerates the seed 42 report in `results/`.
To generate a run with a different seed in another folder, use
`python -m dice --seed 7 --output results-seed-7`.

Run the statistical and end-to-end checks with
`python -m unittest discover -s tests -v`.
