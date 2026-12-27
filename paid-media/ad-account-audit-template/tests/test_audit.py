import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import audit  # noqa: E402
import sample_data  # noqa: E402


class Sample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        sample_data.main(cls.dir)
        cls.res = audit.run(cls.dir, ["acme"])
        cls.got = {(f["check"], f["subject"]) for f in cls.res["findings"]}

    def test_exactly_the_planted_defects(self):
        self.assertEqual(self.got, {
            ("spend_without_conversions", "video_awareness_fr"),
            ("expensive_campaign", "search_generic_uk"),
            ("conversion_gap", "social_retargeting"),
            ("limited_by_budget", "search_core_de"),
            ("search_terms_without_conversions", "search terms"),
            ("brand_flatters_the_average", "brand search"),
            ("possible_double_count", "form_submit + thank_you_page"),
            ("quiet_conversion_action", "demo_booked"),
            ("creative_fatigue", "social_prospecting_dach / static_benchmark_v1"),
        })

    def test_small_term_is_not_reported(self):
        f = next(f for f in self.res["findings"] if f["check"] == "search_terms_without_conversions")
        self.assertNotIn("cloud backup", f["fact"])
        self.assertEqual(f["numbers"]["terms"], 5)
        self.assertEqual(f["numbers"]["cost"], 4180)

    def test_critical_first(self):
        order = [audit.ORDER[f["severity"]] for f in self.res["findings"]]
        self.assertEqual(order, sorted(order))

    def test_missing_file_is_reported_not_guessed(self):
        d = tempfile.mkdtemp()
        sample_data.main(d)
        os.remove(os.path.join(d, "ads.csv"))
        self.assertEqual(audit.run(d)["not_checked"], ["ads.csv"])


class NumberGuard(unittest.TestCase):
    res = {"account": {"cpa": 58.3, "cost": 41250}, "findings": [{"id": "F1", "fact": "Spent 1450 with 0 conversions"}]}

    def test_known_numbers_pass(self):
        self.assertEqual(audit.unknown_numbers("1. Spent 1,450 at 58.30 per lead [F1], 41,250 in total", self.res), [])

    def test_invented_number_is_caught(self):
        self.assertEqual(audit.unknown_numbers("You could save 17,400 a year [F1].", self.res), ["17,400"])


if __name__ == "__main__":
    unittest.main()
