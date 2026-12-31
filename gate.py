"""Evaluate a synthetic release report offline. No credentials or network needed."""
import json
import math
import sys
from pathlib import Path


def evaluate(report):
    if not isinstance(report, dict):
        return ["invalid report"]
    failures = []
    for check in ("tests_passed", "backup_verified", "health_check"):
        if report.get(check) is not True:
            failures.append(check)
    for metric, limit in (("error_percent", 1), ("p95_ms", 300)):
        value = report.get(metric)
        if (type(value) not in (int, float) or
                not 0 <= value <= limit or not math.isfinite(value)):
            failures.append(metric)
    return failures


def main(argv):
    if len(argv) != 2:
        print("usage: python gate.py REPORT.json", file=sys.stderr)
        return 2
    try:
        report = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    failures = evaluate(report)
    print(json.dumps({"release": "hold" if failures else "pass", "failed": failures}))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
