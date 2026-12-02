
import json
import pytest

from benchpilot.core.logger import TestLogger


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.when == "call":

        logger = item.funcargs.get("log")

        if logger and report.passed and logger.has_failures():

            report.outcome = "failed"

            report.longrepr = (
                str(item.path),
                item.location[1],
                (
                    "BenchPilot step validation failed: "
                    f"{logger.step_failed_count} step(s) failed."
                )
            )

        if logger:
            report.user_properties.append(
                (
                    "benchpilot_steps",
                    json.dumps(logger.step_results)
                )
            )

    setattr(item, f"rep_{report.when}", report)


@pytest.fixture
def log(request):

    test_name = request.node.nodeid

    logger = TestLogger(test_name)

    logger.test_start()

    yield logger

    report = getattr(request.node, "rep_call", None)

    if report is None:
        report = getattr(request.node, "rep_setup", None)

    if report is not None and report.skipped:
        status = "SKIPPED"

    elif (
        report is not None and report.failed
    ) or logger.has_failures():
        status = "FAILED"

    elif report is not None and report.passed:
        status = "PASSED"

    else:
        status = "UNKNOWN"

    logger.test_summary(pytest_status=status)
