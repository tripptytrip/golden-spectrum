"""Regression checks for the learned instrument and every reported challenge."""

import csv
import json
import unittest

import numpy as np

from calibrate import integer_factors, plan
from certify import decode, selected
from evaluate import verify
from instrument import example, read
from net import pack, rounded, score, unpack
from world import DATA, cases


def rows(name):
    with (DATA / (name + ".csv")).open() as source:
        return list(csv.DictReader(source))


class Tests(unittest.TestCase):
    def test_fit(self):
        verify()
        m = selected()
        w = integer_factors(m)
        self.assertEqual(np.linalg.matrix_rank(w), 2)
        self.assertEqual(np.count_nonzero(w), 8)
        decode(m)
        raw = json.loads((DATA / "models.json").read_text())["rank2"]
        self.assertEqual(rounded(raw)["matrix"], m["matrix"])
        np.testing.assert_allclose(unpack(pack(np.array(raw["matrix"])), 16), raw["matrix"])
        x, e, p = cases(256, 6681)
        np.testing.assert_allclose(
            score(x, raw), ((x @ np.array(raw["weights"]).T) ** 2).sum(1) + raw["bias"], atol=1e-12
        )
        s = 1 - e * np.cos(p)
        np.testing.assert_allclose(
            score(x, m), (s - 1) ** 2 * (s + 2) / s + 2 * e * np.sin(p), atol=4e-15
        )

    def test_calibration(self):
        # A small segmentation with and without overlap of the input error intervals.
        for high, expected in [([0.0, 1.0], 1.0), ([1.01, 1.01], -0.5)]:
            trial = plan(
                np.array([0.0, 1.0]), np.array(high), np.array([0.0, 3.0]), np.array([2.0, 5.0]), 2
            )
            self.assertAlmostEqual(trial["empirical_min"], expected, places=7)

    def test_pairs(self):
        for label, result in [("apart", "above"), ("together", "below")]:
            x = example(label)
            d = read(x, "0", original=True)
            self.assertEqual(d["decision"], result)
            self.assertEqual(read(x, "0")["decision"], result)
            self.assertEqual(read(x, "0", time=".00953")["messages"], 3)
            self.assertEqual(read(x, ".3", time=".009527")["decision"], "above")
        with self.assertRaises(ValueError):
            read([0] * 15, "0")
        with self.assertRaises(ValueError):
            read(["1.1"] * 16, "0")

    def test_scores(self):
        main = [d for d in rows("scores") if d["panel"] != "census"]
        for model, failures in [
            ("none", 5326),
            ("rank1", 5340),
            ("rank2", 0),
            ("compact", 0),
            ("quadratic", 0),
        ]:
            ms = [d for d in main if d["time"] == "0.0095" and d["rule"] == model]
            self.assertEqual(sum(int(a["count"]) for a in ms), 196608)
            self.assertEqual(sum(int(a["wrong"]) for a in ms), failures)
        for model, failures in [("compact", 1), ("rank2", 12)]:
            ms = [d for d in main if d["time"] == "0.00952" and d["rule"] == model]
            self.assertEqual(sum(int(a["wrong"]) for a in ms), failures)
        self.assertLess(max(float(a["delta_h"] or 0) for a in rows("integrations")), 1e-8)
        self.assertEqual(len(rows("integrations")), 22)

    def test_selection(self):
        self.assertEqual(len(rows("ablation")), 16)
        for row in rows("ablation"):
            self.assertEqual(int(row["wrong"]) > 0, row["used"] == "True")
        res = rows("sizes_test")
        for n, success in [(64, 0), (128, 0), (256, 8), (512, 7), (1024, 8), (2048, 8), (8192, 8)]:
            outcomes = [v for v in res if int(v["n"]) == n]
            self.assertEqual(sum(v["identity"] == "True" for v in outcomes), success)
            self.assertEqual(sum(v["certified"] == "True" for v in outcomes), success)

    def test_fresh(self):
        for row in rows("fresh"):
            if int(row["states"]) == 3 or float(row["time"]) <= 0.009527:
                self.assertEqual(int(row["worst_wrong"]), 0)
            elif int(row["at_limit"]):
                self.assertGreater(int(row["worst_wrong"]), 0)
        for suffix, counts in [("", 0), ("2", 2), ("4", 4), ("16", 16)]:
            data = [r for r in rows("attribution" + suffix) if r["start"] != "spectral"]
            self.assertEqual(len(data), 16)
            self.assertEqual(sum(r["same"] == "True" for r in data), counts)


if __name__ == "__main__":
    unittest.main()
