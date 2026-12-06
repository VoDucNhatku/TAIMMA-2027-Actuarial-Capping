"""Deterministic offline unit tests (G1) for experiment/capping_protocol.py."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capping_protocol as cp


class TestCappingProtocolG1(unittest.TestCase):
    def test_no_leakage_columns_in_features(self):
        overlap = set(cp.FEATURE_COLS) & cp.FORBIDDEN_LEAK_COLS
        self.assertEqual(overlap, set())
        self.assertIn("Area", cp.CAT_COLS)
        self.assertNotIn("Area", cp.NUM_COLS)

    def test_rotating_splits_disjoint_and_exhaustive(self):
        n = 100
        splits = cp.make_rotating_splits(n, rep_seed=101, n_splits=5)
        self.assertEqual(len(splits), 5)
        all_te = []
        all_dv = []
        for tr, dv, te in splits:
            self.assertEqual(len(set(tr) & set(dv)), 0)
            self.assertEqual(len(set(tr) & set(te)), 0)
            self.assertEqual(len(set(dv) & set(te)), 0)
            self.assertEqual(len(tr) + len(dv) + len(te), n)
            all_te.extend(te.tolist())
            all_dv.extend(dv.tolist())
        self.assertEqual(sorted(all_te), list(range(n)))
        self.assertEqual(sorted(all_dv), list(range(n)))

    def test_lorenz_gini_scale_invariance_and_rate_ordering(self):
        rng = np.random.RandomState(7)
        expo = rng.uniform(0.05, 1.0, size=500)
        rate = np.full(500, 100.0)
        # Constant rate with loss proportional to exposure must yield ~0 Gini.
        # Sorting by total policy amount (rate * expo) would falsely inflate Gini!
        y_amount = 100.0 * expo
        g_rate = cp.lorenz_gini(y_amount, rate, expo)
        self.assertAlmostEqual(g_rate, 0.0, places=6)

        # Positive scale factor must leave Lorenz Gini invariant.
        pred_var = rng.gamma(2.0, 50.0, size=500)
        y_noisy = pred_var * expo * rng.uniform(0.5, 1.5, size=500)
        g1 = cp.lorenz_gini(y_noisy, pred_var, expo)
        g2 = cp.lorenz_gini(y_noisy, 7.25 * pred_var, expo)
        self.assertAlmostEqual(g1, g2, places=12)

    def test_two_way_gini_properties(self):
        rng = np.random.RandomState(13)
        expo = rng.uniform(0.1, 1.0, size=400)
        base = rng.uniform(50.0, 200.0, size=400)
        alt = base * rng.uniform(0.8, 1.4, size=400)
        y = alt * expo
        self.assertEqual(cp.two_way_gini(y, base, base, expo), 0.0)
        g_orig = cp.two_way_gini(y, base, alt, expo)
        g_scaled = cp.two_way_gini(y, 3.5 * base, 0.4 * alt, expo)
        self.assertAlmostEqual(g_orig, g_scaled, places=12)
        self.assertGreater(g_orig, 0.0)

    def test_nadeau_bengio_analytic(self):
        diffs = np.array([1.0, 2.0, 3.0, 2.0, 2.0])
        out = cp.nadeau_bengio_test(diffs, train_frac=0.6, eval_frac=0.2)
        mean_d = 2.0
        sd_d = np.std(diffs, ddof=1)
        expected_se = np.sqrt((1.0 / 5.0 + 0.2 / 0.6) * (sd_d ** 2))
        self.assertAlmostEqual(out["mean_diff"], mean_d, places=12)
        self.assertAlmostEqual(out["se_nb"], expected_se, places=12)
        self.assertAlmostEqual(out["t_nb"], mean_d / expected_se, places=12)

    def test_lorenz_gini_tie_grouping_and_row_permutation_invariance(self):
        # Tied constant rate predictions must always return 0.0 regardless of row ordering!
        self.assertEqual(cp.lorenz_gini(np.array([0.0, 100.0]), np.array([5.0, 5.0]), np.array([1.0, 1.0])), 0.0)
        self.assertEqual(cp.lorenz_gini(np.array([100.0, 0.0]), np.array([5.0, 5.0]), np.array([1.0, 1.0])), 0.0)
        rng = np.random.RandomState(99)
        tiers = rng.choice([10.0, 25.0, 80.0, 200.0], size=1000)
        expo = rng.uniform(0.1, 1.0, size=1000)
        losses = tiers * expo * rng.exponential(1.0, size=1000)
        g_orig = cp.lorenz_gini(losses, tiers, expo)
        perm = rng.permutation(1000)
        g_perm = cp.lorenz_gini(losses[perm], tiers[perm], expo[perm])
        self.assertAlmostEqual(g_orig, g_perm, places=14)
        self.assertGreater(g_orig, 0.0)

    def test_holm_adjustment(self):
        adj = cp.holm_adjust([0.01, 0.04, 0.03, 0.20])
        # Sorted: 0.01 (*4=0.04), 0.03 (*3=0.09), 0.04 (*2=0.08 -> max=0.09), 0.20 (*1=0.20)
        self.assertEqual([round(x, 6) for x in adj], [0.04, 0.09, 0.09, 0.20])


if __name__ == "__main__":
    unittest.main()
