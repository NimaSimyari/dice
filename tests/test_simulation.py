import unittest
from collections import Counter

from dice.simulation import (
    BATCH_SIZE,
    FACES,
    FAIR_PROBABILITY,
    ROLL_COUNT,
    count_faces,
    fair_face_batch_distribution,
    roll_die,
    running_face_probabilities,
    running_means,
    split_batches,
    summarize_faces,
    wilson_interval,
)


class SimulationTests(unittest.TestCase):
    def test_seed_reproduces_10000_valid_rolls(self):
        rolls = roll_die(seed=42)
        self.assertEqual(len(rolls), ROLL_COUNT)
        self.assertEqual(set(rolls), set(FACES))
        self.assertEqual(roll_die(seed=42), rolls)
        self.assertNotEqual(roll_die(seed=43), rolls)

    def test_face_summary_includes_unobserved_faces(self):
        summary = summarize_faces([1, 1, 6])
        self.assertEqual([row.face for row in summary], list(FACES))
        self.assertEqual([row.count for row in summary], [2, 0, 0, 0, 0, 1])
        self.assertAlmostEqual(sum(row.probability for row in summary), 1)
        self.assertTrue(all(row.expected_count == 0.5 for row in summary))

    def test_batches_preserve_roll_order_and_totals(self):
        rolls = roll_die()
        batches = split_batches(rolls)
        self.assertEqual(len(batches), 100)
        self.assertTrue(all(len(batch) == BATCH_SIZE for batch in batches))
        self.assertEqual([face for batch in batches for face in batch], rolls)
        combined = Counter()
        for batch in batches:
            combined.update(count_faces(batch))
        self.assertEqual(combined, Counter(rolls))
        with self.assertRaises(ValueError):
            split_batches(rolls, batch_size=33)

    def test_running_statistics_match_each_prefix(self):
        rolls = [1, 3, 5, 3]
        self.assertEqual(running_means(rolls), [1, 2, 3, 3])
        probabilities = running_face_probabilities(rolls)
        self.assertEqual(probabilities[3], [0, 0.5, 1 / 3, 0.5])
        for index in range(len(rolls)):
            self.assertAlmostEqual(sum(series[index] for series in probabilities.values()), 1)

    def test_wilson_interval_for_fifty_hits_in_one_hundred(self):
        low, high = wilson_interval(50, 100)
        self.assertAlmostEqual(low, 0.40383153)
        self.assertAlmostEqual(high, 0.59616847)
        self.assertAlmostEqual(wilson_interval(0, 100)[0], 0)
        self.assertAlmostEqual(wilson_interval(100, 100)[1], 1)

    def test_binomial_probabilities_sum_to_one_and_have_expected_mean(self):
        distribution = fair_face_batch_distribution(BATCH_SIZE)
        self.assertEqual(len(distribution), BATCH_SIZE + 1)
        self.assertAlmostEqual(sum(distribution), 1)
        self.assertAlmostEqual(
            sum(hits * probability for hits, probability in enumerate(distribution)),
            BATCH_SIZE * FAIR_PROBABILITY,
        )
