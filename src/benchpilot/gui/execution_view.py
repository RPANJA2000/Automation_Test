
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPlainTextEdit,
    QSplitter,
    QMessageBox,
)
from PySide6.QtCore import Qt

from benchpilot.core.execution_suite_manager import ExecutionSuiteManager


class ExecutionView(QWidget):

    def __init__(self):
        super().__init__()

        self.suite_manager = ExecutionSuiteManager()

        self._setup_ui()
        self.refresh_suites()
        self.total_steps = 0
        self.passed_steps = 0
        self.failed_steps = 0

    def _setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(15)

        heading = QLabel("Test Execution")
        heading.setObjectName("page_heading")

        description = QLabel(
            "Prepare, execute and monitor embedded validation tests."
        )
        description.setObjectName("page_description")

        # Execution suites section
        suite_heading = QLabel("Execution Suites")
        suite_heading.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        suite_toolbar = QHBoxLayout()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_suites)

        self.delete_suite_button = QPushButton("Delete Suite")
        self.delete_suite_button.setEnabled(False)
        self.delete_suite_button.clicked.connect(
            self.delete_selected_suite
        )

        self.run_button = QPushButton("Run Selected Suite")
        self.run_button.setObjectName("run_button")
        self.run_button.setMinimumHeight(42)
        self.run_button.setEnabled(False)

        suite_toolbar.addWidget(self.refresh_button)
        suite_toolbar.addWidget(self.delete_suite_button)
        suite_toolbar.addStretch()
        suite_toolbar.addWidget(self.run_button)

        self.suite_table = QTableWidget()
        self.suite_table.setColumnCount(4)
        self.suite_table.setHorizontalHeaderLabels([
            "Suite Name",
            "Test Targets",
            "Status",
            "Created At"
        ])

        self.suite_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.suite_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.suite_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self.suite_table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )

        self.suite_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.suite_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.suite_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.suite_table.itemSelectionChanged.connect(
            self._update_suite_controls
        )

        self.suite_status_label = QLabel(
            "No execution suites available."
        )
        self.suite_status_label.setObjectName("page_description")

        # Execution monitor section
        monitor_heading = QLabel("Execution Monitor")
        monitor_heading.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        self.status_label = QLabel("Ready to execute tests.")
        self.status_label.setObjectName("page_description")

        # Step summary counters
        counter_layout = QHBoxLayout()

        self.total_steps_label = QLabel("Total Steps: 0")
        self.passed_steps_label = QLabel("Passed: 0")
        self.failed_steps_label = QLabel("Failed: 0")

        self.total_steps_label.setStyleSheet(
            "color: #cbd5e1; font-size: 13px; font-weight: bold;"
        )

        self.passed_steps_label.setStyleSheet(
            "color: #22c55e; font-size: 13px; font-weight: bold;"
        )

        self.failed_steps_label.setStyleSheet(
            "color: #ef4444; font-size: 13px; font-weight: bold;"
        )

        counter_layout.addWidget(self.total_steps_label)
        counter_layout.addWidget(self.passed_steps_label)
        counter_layout.addWidget(self.failed_steps_label)
        counter_layout.addStretch()

        # Test results table
        test_results_heading = QLabel("Test Results")
        test_results_heading.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        self.results_table = QTableWidget()
        self.results_table.setColumnCount(4)
        self.results_table.setHorizontalHeaderLabels([
            "Test Case",
            "Status",
            "Duration",
            "Details"
        ])

        self.results_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.results_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.results_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self.results_table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )

        self.results_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        # Step results table
        step_results_heading = QLabel("Step Results")
        step_results_heading.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        self.step_results_table = QTableWidget()
        self.step_results_table.setColumnCount(9)
        self.step_results_table.setHorizontalHeaderLabels([
            "Test Case",
            "Step",
            "Description",
            "Requirement",
            "Expected",
            "Actual",
            "Result",
            "Status",
            "Duration"
        ])

        header = self.step_results_table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            5, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            6, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            7, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            8, QHeaderView.ResizeMode.ResizeToContents
        )

        self.step_results_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.step_results_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        # Execution log viewer
        logs_heading = QLabel("Execution Logs")
        logs_heading.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        self.log_viewer = QPlainTextEdit()
        self.log_viewer.setReadOnly(True)
        self.log_viewer.setPlaceholderText(
            "Execution logs will appear here..."
        )

        self.log_viewer.setStyleSheet("""
            QPlainTextEdit {
                background-color: #11161d;
                color: #b8c7d9;
                border: 1px solid #303844;
                border-radius: 6px;
                font-family: monospace;
                font-size: 12px;
            }
        """)

        # Monitor layout
        test_results_widget = QWidget()
        test_results_layout = QVBoxLayout(test_results_widget)
        test_results_layout.setContentsMargins(0, 0, 0, 0)
        test_results_layout.addWidget(test_results_heading)
        test_results_layout.addWidget(self.results_table)

        step_results_widget = QWidget()
        step_results_layout = QVBoxLayout(step_results_widget)
        step_results_layout.setContentsMargins(0, 0, 0, 0)
        step_results_layout.addWidget(step_results_heading)
        step_results_layout.addWidget(self.step_results_table)

        logs_widget = QWidget()
        logs_layout = QVBoxLayout(logs_widget)
        logs_layout.setContentsMargins(0, 0, 0, 0)
        logs_layout.addWidget(logs_heading)
        logs_layout.addWidget(self.log_viewer)

        monitor_splitter = QSplitter(Qt.Orientation.Vertical)
        monitor_splitter.addWidget(test_results_widget)
        monitor_splitter.addWidget(step_results_widget)
        monitor_splitter.addWidget(logs_widget)

        monitor_splitter.setSizes([180, 250, 180])

        # Assemble page
        layout.addWidget(heading)
        layout.addWidget(description)

        layout.addWidget(suite_heading)
        layout.addLayout(suite_toolbar)
        layout.addWidget(self.suite_table)
        layout.addWidget(self.suite_status_label)
        layout.addLayout(counter_layout)

        layout.addWidget(monitor_heading)
        layout.addWidget(self.status_label)
        layout.addWidget(monitor_splitter, 1)

    def refresh_suites(self):

        suites = self.suite_manager.get_suites()

        self.suite_table.setRowCount(0)

        for suite in suites:

            row = self.suite_table.rowCount()
            self.suite_table.insertRow(row)

            created_at = suite["created_at"].replace("T", " ")

            values = [
                suite["name"],
                str(len(suite["targets"])),
                suite["status"],
                created_at
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                if column == 0:
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        suite["suite_id"]
                    )

                self.suite_table.setItem(row, column, item)

        self.suite_status_label.setText(
            f"{len(suites)} execution suite(s) available."
            if suites
            else "No execution suites available."
        )

        self._update_suite_controls()

    def get_selected_suite(self):

        selected_rows = (
            self.suite_table.selectionModel().selectedRows()
        )

        if not selected_rows:
            return None

        row = selected_rows[0].row()

        suite_id = self.suite_table.item(
            row, 0
        ).data(Qt.ItemDataRole.UserRole)

        return self.suite_manager.get_suite(suite_id)

    def _update_suite_controls(self):

        suite_selected = self.get_selected_suite() is not None

        self.run_button.setEnabled(suite_selected)
        self.delete_suite_button.setEnabled(suite_selected)

    def delete_selected_suite(self):

        suite = self.get_selected_suite()

        if not suite:
            return

        confirmation = QMessageBox.question(
            self,
            "Delete Execution Suite",
            f"Delete suite '{suite['name']}'?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:

            self.suite_manager.delete_suite(suite["suite_id"])
            self.refresh_suites()

    def add_test_result(self, result):

        row = self.results_table.rowCount()
        self.results_table.insertRow(row)

        values = [
            result["name"],
            result["status"],
            f'{result["duration"]:.3f}s',
            result["details"]
        ]

        for column, value in enumerate(values):

            item = QTableWidgetItem(str(value))
            item.setToolTip(str(value))

            self.results_table.setItem(row, column, item)

    def add_step_result(self, result):

        row = self.step_results_table.rowCount()
        self.step_results_table.insertRow(row)

        duration = result.get("duration", 0.0)
        status = result.get("status", "").upper()

        values = [
            result.get("test_name", ""),
            str(result.get("step_number", "")),
            result.get("description", ""),
            result.get("requirement_id") or "N/A",
            str(result.get("expected", "")),
            str(result.get("actual", "")),
            result.get("result", ""),
            status,
            f"{duration * 1000:.2f}ms"
        ]

        for column, value in enumerate(values):

            item = QTableWidgetItem(str(value))
            item.setToolTip(str(value))

            if column == 7:

                if status == "PASSED":
                    item.setForeground(Qt.GlobalColor.green)

                elif status == "FAILED":
                    item.setForeground(Qt.GlobalColor.red)

            self.step_results_table.setItem(row, column, item)

        self.total_steps += 1

        if status == "PASSED":
            self.passed_steps += 1

        elif status == "FAILED":
            self.failed_steps += 1

        self.total_steps_label.setText(
            f"Total Steps: {self.total_steps}"
        )

        self.passed_steps_label.setText(
            f"Passed: {self.passed_steps}"
        )

        self.failed_steps_label.setText(
            f"Failed: {self.failed_steps}"
        )

        self.step_results_table.scrollToBottom()

    def append_log(self, message):

        self.log_viewer.appendPlainText(message)

    def reset_execution(self):

        self.results_table.setRowCount(0)
        self.step_results_table.setRowCount(0)
        self.log_viewer.clear()

        self.total_steps = 0
        self.passed_steps = 0
        self.failed_steps = 0

        self.total_steps_label.setText("Total Steps: 0")
        self.passed_steps_label.setText("Passed: 0")
        self.failed_steps_label.setText("Failed: 0")

        self.status_label.setText(
            "Starting test execution..."
        )