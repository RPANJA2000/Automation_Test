
from datetime import datetime
from pathlib import Path
import threading
import time


class TestLogger:

    def __init__(self, test_name, log_directory="logs"):

        self.test_name = test_name
        self.log_directory = Path(log_directory)

        self.proc_num = 0
        self.step_passed_count = 0
        self.step_failed_count = 0

        self.step_results = []

        self.current_step_description = ""
        self._step_start_time = None

        self._lock = threading.Lock()

        parts = test_name.split("::")

        self.module_name = (
            parts[0].split("/")[1]
            if "/" in parts[0]
            else "General"
        )

        self.file_name = Path(parts[0]).stem
        self.method_name = parts[-1]

        self.test_log_directory = (
            self.log_directory /
            self.module_name /
            self.file_name
        )

        self.test_log_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        self.log_file = (
            self.test_log_directory /
            f"{self._safe_filename(self.method_name)}_{self.timestamp}.log"
        )

    @staticmethod
    def _safe_filename(name):

        return "".join(
            char if char.isalnum() or char in "-_" else "_"
            for char in name
        )

    def _write(self, level, message):

        timestamp = datetime.now().astimezone().isoformat(
            timespec="milliseconds"
        )

        log_entry = (
            f"[{timestamp}] "
            f"[{level.upper()}] "
            f"{message}\n"
        )

        with self._lock:

            with self.log_file.open("a", encoding="utf-8") as file:
                file.write(log_entry)

        print(log_entry.rstrip(), flush=True)

    def test_start(self, test_name=None):

        if test_name:
            self.test_name = test_name

        self._write(
            "INFO",
            f"TEST STARTED: {self.test_name}"
        )

    @staticmethod
    def _format_duration(duration):

        if duration < 1:
            return f"{duration * 1000:.2f}ms"

        return f"{duration:.3f}s"

    def step_description(self, description):

        self.proc_num += 1

        self.current_step_description = description
        self._step_start_time = time.perf_counter()

    def _get_step_duration(self):

        if self._step_start_time is None:
            return 0.0

        duration = time.perf_counter() - self._step_start_time

        self._step_start_time = None

        return duration

    def _record_step(
        self,
        status,
        message,
        expected=None,
        actual=None,
        requirement_id=None,
        duration=0.0
    ):

        step = {
            "step_number": self.proc_num,
            "description": self.current_step_description,
            "requirement_id": requirement_id,
            "expected": expected,
            "actual": actual,
            "result": message,
            "status": status,
            "duration": round(duration, 6)
        }

        self.step_results.append(step)

        log_block = (
            f"\n"
            f"========== STEP {self.proc_num} START ==========\n"
            f"Description : {step['description']}\n"
            f"Requirement : {requirement_id or 'N/A'}\n"
            f"Expected    : {expected}\n"
            f"Actual      : {actual}\n"
            f"\n"
            f"Result      : {message}\n"
            f"Duration    : {self._format_duration(duration)}\n"
            f"\n"
            f"[{status}]\n"
            f"========== STEP {self.proc_num} END =========="
        )

        self._write(status, log_block)

    def step_check(
        self,
        pass_message,
        fail_message,
        expected,
        actual,
        requirement_id=None
    ):

        duration = self._get_step_duration()

        if expected == actual:

            self.step_passed_count += 1

            self._record_step(
                status="PASSED",
                message=pass_message,
                expected=expected,
                actual=actual,
                requirement_id=requirement_id,
                duration=duration
            )

            return True

        self.step_failed_count += 1

        self._record_step(
            status="FAILED",
            message=fail_message,
            expected=expected,
            actual=actual,
            requirement_id=requirement_id,
            duration=duration
        )

        return False

    def step_passed(self, message):

        self.step_passed_count += 1

        self._record_step(
            status="PASSED",
            message=message,
            duration=self._get_step_duration()
        )

    def step_failed(self, message):

        self.step_failed_count += 1

        self._record_step(
            status="FAILED",
            message=message,
            duration=self._get_step_duration()
        )

    def has_failures(self):

        return self.step_failed_count > 0

    def set_test_status(self, status, details=""):

        if status.upper() == "FAILED":

            self._write(
                "FAIL",
                f"PYTEST FAILURE: {details}"
            )

        elif status.upper() == "SKIPPED":

            self._write(
                "SKIP",
                f"TEST SKIPPED: {details}"
            )

    def log_info(self, message):

        self._write("INFO", message)

    def log_error(self, message):

        self._write("ERROR", message)

    def test_summary(self, pytest_status=None):

        if pytest_status:
            status = pytest_status.upper()

        else:
            status = (
                "FAILED"
                if self.has_failures()
                else "PASSED"
            )

        self._write(
            "SUMMARY",
            f"TEST {status} | "
            f"Passed Steps: {self.step_passed_count} | "
            f"Failed Steps: {self.step_failed_count}"
        )

        return status
