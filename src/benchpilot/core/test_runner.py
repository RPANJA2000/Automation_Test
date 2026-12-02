
import json
import sys
import pytest


class TestResultPlugin:

    def __init__(self):

        self.results = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0
        }

    def pytest_runtest_logreport(self, report):

        if report.when != "call":
            return

        self.results["total"] += 1

        if report.passed:
            self.results["passed"] += 1

        elif report.failed:
            self.results["failed"] += 1

        elif report.skipped:
            self.results["skipped"] += 1

        # Extract structured BenchPilot step records.
        for key, value in report.user_properties:

            if key == "benchpilot_steps":

                steps = json.loads(value)

                for step in steps:

                    step["test_name"] = report.nodeid

                    print(
                        "BENCHPILOT_STEP:" + json.dumps(step),
                        flush=True
                    )

        result = {
            "name": report.nodeid,
            "status": report.outcome.upper(),
            "duration": report.duration,
            "details": report.longreprtext if report.failed else ""
        }

        print(
            "BENCHPILOT_RESULT:" + json.dumps(result),
            flush=True
        )


def main():

    test_targets = sys.argv[1:] or ["tests/"]

    plugin = TestResultPlugin()

    exit_code = pytest.main(
        [*test_targets, "-q", "-s"],
        plugins=[plugin]
    )

    summary = {
        **plugin.results,
        "exit_code": int(exit_code)
    }

    print(
        "BENCHPILOT_SUMMARY:" + json.dumps(summary),
        flush=True
    )

    sys.exit(int(exit_code))


if __name__ == "__main__":
    main()
