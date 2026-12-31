import unittest
from gate import evaluate

BASE = dict(tests_passed=True, backup_verified=True, health_check=True,
            error_percent=0.2, p95_ms=172)


class GateTest(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(evaluate(BASE), [])

    def test_thresholds_inclusive(self):
        self.assertEqual(evaluate(dict(BASE, error_percent=1, p95_ms=300)), [])

    def test_unknown_input(self):
        for value in [None, 3, "true", []]:
            self.assertEqual(evaluate(value), ["invalid report"])

    def test_missing_fields(self):
        for key in BASE:
            incomplete = BASE.copy()
            incomplete.pop(key)
            self.assertEqual(evaluate(incomplete), [key])

    def test_boolean_checks(self):
        for key in ("tests_passed", "backup_verified", "health_check"):
            for value in ("true", 1, None, False):
                self.assertEqual(evaluate(dict(BASE, **{key: value})), [key])

    def test_metrics_fail_closed(self):
        for key in ("p95_ms", "error_percent"):
            for value in (None, -1, True, "0", float("nan"), float("inf")):
                self.assertEqual(evaluate(dict(BASE, **{key: value})), [key])

    def test_collect_all_failures(self):
        report = dict(BASE, backup_verified=False, p95_ms=301, error_percent=1.1)
        self.assertEqual(evaluate(report), ["backup_verified", "error_percent", "p95_ms"])


if __name__ == "__main__":
    unittest.main()
