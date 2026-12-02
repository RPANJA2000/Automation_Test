
import json
import subprocess
import sys

from benchpilot.core.history_manager import HistoryManager


class ExecutionManager:

    def __init__(self):

        self.exit_code = None
        self.results = {}
        self.history = HistoryManager()

    def run_tests(
        self,
        targets=None,
        execution_name="Manual Execution",
        on_test_result=None,
        on_step_result=None,
        on_log=None
    ):

        if isinstance(targets, str):
            targets = [targets]

        targets = targets or ["tests/"]

        self.results = {}

        execution_id = self.history.start_execution(
            execution_name
        )

        command = [
            sys.executable,
            "-m",
            "benchpilot.core.test_runner",
            *targets
        ]

        summary = None

        try:

            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            for line in process.stdout:

                line = line.rstrip()

                step_marker = "BENCHPILOT_STEP:"
                result_marker = "BENCHPILOT_RESULT:"
                summary_marker = "BENCHPILOT_SUMMARY:"

                if step_marker in line:

                    step_json = line.split(
                        step_marker, 1
                    )[1]

                    step_data = json.loads(step_json)

                    if on_step_result:
                        on_step_result(step_data)

                elif result_marker in line:

                    result_json = line.split(
                        result_marker, 1
                    )[1]

                    result_data = json.loads(result_json)

                    self.history.add_test_result(
                        execution_id,
                        result_data
                    )

                    if on_test_result:
                        on_test_result(result_data)

                elif summary_marker in line:

                    summary_json = line.split(
                        summary_marker, 1
                    )[1]

                    summary = json.loads(summary_json)

                elif line and on_log:

                    on_log(line)

            process.wait()

            self.exit_code = process.returncode

            self.results = summary or {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "skipped": 0,
                "exit_code": self.exit_code
            }

            self.results["execution_id"] = execution_id

            self.history.complete_execution(
                execution_id,
                self.results
            )

            return self.results

        except Exception as exc:

            if on_log:
                on_log(f"[EXECUTION ERROR] {exc}")

            self.results = {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "skipped": 0,
                "exit_code": -1,
                "execution_id": execution_id
            }

            self.history.complete_execution(
                execution_id,
                self.results
            )

            raise
