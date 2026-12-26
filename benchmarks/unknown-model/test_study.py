"""Regression checks for reporting, proof inputs and both observation tools."""

import csv
import hashlib
import unittest

from bounds import R, bracket
from observer import recommend
from physics import DATA, H, calibration, contact, design
from planner import schedule


def rows(name):
    with (DATA / (name + ".csv")).open() as source:
        return list(csv.DictReader(source))


class Tests(unittest.TestCase):
    def test_fixed_inputs(self):
        for name, digest in [
            ("laws", "3fcfb3b960ec587b2dd03f9d2fdafd74e6314731fbfca48fede155bed36139e0"),
            ("protocols", "12c05f30a31f7ea12558ac3ada7f357b470abc90f89d57362e0d54ef518997f4"),
        ]:
            self.assertEqual(
                hashlib.sha256((DATA / (name + ".csv")).read_bytes()).hexdigest(), digest
            )

    def test_bounds(self):
        for i in range(6):
            d = i / 20
            for k in (0, 0.125, 0.25):
                times = {}
                for kind in ("flat", "position", "witness", "rate", "known_flat"):
                    root = bracket(R(str(d)), R(str(k)), kind)
                    times[kind] = root
                    t = (
                        contact(d, k, "constant", 0)[0]
                        if kind == "known_flat"
                        else contact(d, k, kind)[0]
                    )
                    self.assertLess(abs(root - R(t)), R("1e-16"))
                self.assertLess(times["position"], times["witness"])
                self.assertLess(times["flat"], times["known_flat"])
                lo, hi = calibration(d, k)
                self.assertLessEqual(lo, hi)

    def test_plateau(self):
        self.assertEqual(contact(0.25, 0.25, "flat"), contact(0.25, 0.25, "constant", 0.0013))
        self.assertGreater(design(0.0094, 0.05, 0.25, "position")[0] / H, 0.013)

    def test_base(self):
        self.assertEqual(schedule(centre_error=".25")["status"], "withhold")
        self.assertEqual(schedule(clock="1e-8")["status"], "ready")
        self.assertEqual(schedule(clock="4e-9", guard=True)["status"], "ready")
        self.assertEqual(schedule(clock="1e-8", guard=True)["status"], "withhold")
        self.assertEqual(schedule(guard=True, reading=".353549486")["status"], "decline")
        self.assertEqual(schedule(guard=True, reading=".353549488")["status"], "above")
        self.assertEqual(schedule(guard=True, reading=".353549480")["status"], "below")
        for kind in ("flat", "position", "rate", "either"):
            self.assertEqual(schedule(time=0, family=kind)["status"], "ready")
            self.assertEqual(schedule(time=".014", family=kind)["status"], "withhold")
        for args in [
            {"centre": ".355"},
            {"error": "1"},
            {"time": "-1"},
            {"clock": ".01"},
            {"centre_error": "-.01"},
        ]:
            with self.assertRaises(ValueError):
                schedule(**args)

    def test_binary(self):
        self.assertEqual(recommend(".0094")["status"], "one more bit required")
        self.assertEqual(
            recommend(".0094", "apart", reading=".35354948566076951")["status"], "above"
        )
        self.assertEqual(
            recommend(".0094", "together", reading=".35354948566076951")["status"], "below"
        )
        for t in (".0094", ".0095", ".00952"):
            self.assertLess(
                R(recommend(t, "apart")["threshold"]), R(recommend(t, "together")["threshold"])
            )
        self.assertEqual(recommend(".0093996")["status"], "ready")
        self.assertEqual(
            recommend(".00939", reading=".3535494939645799155")["status"], "inconsistent"
        )
        with self.assertRaises(ValueError):
            recommend(".0093999")
        with self.assertRaises(ValueError):
            recommend(".0094", "apart", centre="0.3")

    def test_data(self):
        sample = rows("sample")
        self.assertEqual(sum(int(r["trials"]) for r in sample), 294912)
        self.assertTrue(all(int(r["failed"]) == 0 for r in sample))
        contacts = rows("contacts")
        self.assertEqual(len(contacts), 138)
        self.assertLess(max(float(r["contact_error_h"]) for r in contacts), 1e-8)
        self.assertTrue(all(float(r["terminal_half_gap_h"]) == 0 for r in contacts))
        data = rows("binaries")
        self.assertEqual(len(data), 10)
        for r in data:
            self.assertEqual(float(r["time"]) >= 0.0094, float(r["half_distance_h"]) < 0.25)
            self.assertLess(float(r["matched_terminal_distance"]), 1e-11)
        scores = rows("scores")
        self.assertEqual(len(scores), 432)
        for d, expected in [(0.05, [107520, 0, 31425]), (0.25, [107520, 420, 31437])]:
            sub = [r for r in scores if r["group"] != "outside" and float(r["d"]) == d]
            self.assertEqual(
                [sum(int(r[k]) for r in sub) for k in ("count", "failed", "nominal_failed")],
                expected,
            )
        for g, expected in [
            ("within", [107520, 0, 0, 0]),
            ("wider", [101376, 91, 198, 0]),
            ("outside", [3072, 6, 0, 6]),
        ]:
            sub = [r for r in rows("guard") if r["group"] == g]
            self.assertEqual(
                [
                    sum(int(r[k]) for r in sub)
                    for k in ("count", "plain_wrong", "withheld", "guarded_wrong")
                ],
                expected,
            )


if __name__ == "__main__":
    unittest.main()
