import unittest
from src.analysis import load_cases,summarize,total_hours

class TestProcessAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=load_cases()
        cls.summary=summarize(cls.cases)
    def test_unique_cases(self):
        self.assertEqual(len(self.cases),1200)
        self.assertEqual(len({r["case_id"] for r in self.cases}),1200)
    def test_positive_times(self):
        self.assertTrue(all(total_hours(r,"as_is")>0 and total_hours(r,"to_be")>0 for r in self.cases))
    def test_route_counts(self):
        self.assertEqual(self.summary["all"]["cases"],self.summary["standard"]["cases"]+self.summary["exception"]["cases"])
    def test_nonnegative_savings(self):
        self.assertGreater(self.summary["all"]["handling_hours_saved"],0)
    def test_sla_range(self):
        for key in ("all","standard","exception"):
            for mode in ("as_is","to_be"):
                self.assertTrue(0<=self.summary[key][mode]["sla_48h_pct"]<=100)

    def test_empty_route_has_no_timing_average(self):
        row = dict(self.cases[0], route="standard")
        result = summarize([row])
        self.assertEqual(result["exception"]["cases"], 0)
        self.assertIsNone(result["exception"]["as_is"]["mean_h"])
        self.assertIsNone(result["exception"]["to_be"]["sla_48h_pct"])

    def test_exact_48_hours_is_within_sla(self):
        row = dict(self.cases[0], as_is_intake_h=48, as_is_verify_h=0,
                   as_is_decision_h=0, as_is_refund_h=0)
        self.assertEqual(summarize([row])["all"]["as_is"]["sla_48h_pct"], 100)

    def test_rejects_bad_route_or_time(self):
        for row in (dict(self.cases[0], route="invalid"),
                    dict(self.cases[0], as_is_intake_h=-1),
                    dict(self.cases[0], as_is_verify_h=float("nan"))):
            with self.subTest(row=row), self.assertRaises(ValueError):
                summarize([row])
        with self.assertRaisesRegex(ValueError, "duplicate case"):
            summarize([self.cases[0], self.cases[0]])

    def test_zero_baseline_has_no_relative_reduction(self):
        row = dict(self.cases[0], as_is_intake_h=0, as_is_verify_h=0,
                   as_is_decision_h=0, as_is_refund_h=0)
        self.assertIsNone(summarize([row])["all"]["mean_cycle_time_reduction_pct"])

if __name__=="__main__": unittest.main()
