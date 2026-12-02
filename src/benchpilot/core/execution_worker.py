
from PySide6.QtCore import QObject, Signal

from benchpilot.core.execution_manager import ExecutionManager


class ExecutionWorker(QObject):

    finished = Signal(dict)
    error = Signal(str)
    test_result = Signal(dict)
    step_result = Signal(dict)
    log_message = Signal(str)

    def __init__(
        self,
        targets=None,
        execution_name="Manual Execution"
    ):
        super().__init__()

        self.targets = targets or ["tests/"]
        self.execution_name = execution_name

    def run(self):

        try:

            manager = ExecutionManager()

            results = manager.run_tests(
                self.targets,
                execution_name=self.execution_name,
                on_test_result=self.test_result.emit,
                on_step_result=self.step_result.emit,
                on_log=self.log_message.emit
            )

            self.finished.emit(results)

        except Exception as exc:

            self.error.emit(str(exc))
