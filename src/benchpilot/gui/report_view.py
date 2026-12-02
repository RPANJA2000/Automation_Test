from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QGroupBox,
    QPushButton,
    QMessageBox,
)
from PySide6.QtCore import Qt

from benchpilot.core.history_manager import HistoryManager


class ReportView(QWidget):

    def __init__(self):
        super().__init__()

        self.history = HistoryManager()

        self._setup_ui()
        self.refresh_history()

    def _setup_ui(self):

        layout = QVBoxLayout(self)

        # Page heading
        heading = QLabel("Execution Reports")
        heading.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        layout.addWidget(heading)

        # Overall statistics
        stats_group = QGroupBox("Overall Statistics")
        stats_layout = QHBoxLayout(stats_group)

        self.total_executions = QLabel("Executions: 0")
        self.total_tests = QLabel("Tests: 0")
        self.passed_tests = QLabel("Passed: 0")
        self.failed_tests = QLabel("Failed: 0")
        self.skipped_tests = QLabel("Skipped: 0")

        self.stat_labels = [
            self.total_executions,
            self.total_tests,
            self.passed_tests,
            self.failed_tests,
            self.skipped_tests
        ]

        for label in self.stat_labels:
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            stats_layout.addWidget(label)

        layout.addWidget(stats_group)

        # Execution history
        history_group = QGroupBox("Execution History")
        history_layout = QVBoxLayout(history_group)

        self.history_table = QTableWidget()

        self.history_table.setColumnCount(7)

        self.history_table.setHorizontalHeaderLabels([
            "Suite Name",
            "Execution ID",
            "Start Time (UTC)",
            "Total",
            "Passed",
            "Failed",
            "Exit Code"
        ])
        self.history_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.history_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.history_table.setSelectionMode(
            QTableWidget.SelectionMode.ExtendedSelection
        )

        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.history_table.itemSelectionChanged.connect(
            self._load_selected_execution
        )

        self.history_table.itemSelectionChanged.connect(
            self._update_delete_button
        )

        history_layout.addWidget(self.history_table)
        self.delete_button = QPushButton("Delete Selected Execution")
        self.delete_button.setEnabled(False)

        self.delete_button.clicked.connect(
            self._delete_selected_execution
        )

        history_layout.addWidget(self.history_table)

        # Deletion controls
        delete_layout = QHBoxLayout()

        self.delete_selected_button = QPushButton("Delete Selected")
        self.delete_selected_button.setEnabled(False)

        self.delete_all_button = QPushButton("Delete All")

        self.delete_selected_button.clicked.connect(
            self._delete_selected_execution
        )

        self.delete_all_button.clicked.connect(
            self._delete_all_executions
        )

        delete_layout.addWidget(self.delete_selected_button)
        delete_layout.addWidget(self.delete_all_button)

        history_layout.addLayout(delete_layout)

        layout.addWidget(history_group)

        # Individual test results
        results_group = QGroupBox("Test Details")
        results_layout = QVBoxLayout(results_group)

        self.results_table = QTableWidget()

        self.results_table.setColumnCount(4)
        self.results_table.setHorizontalHeaderLabels([
            "Test Case",
            "Status",
            "Duration (s)",
            "Details"
        ])

        self.results_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.results_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        results_layout.addWidget(self.results_table)
        layout.addWidget(results_group)

    def refresh_history(self):

        self._load_statistics()
        self._load_execution_history()

    def _load_statistics(self):

        stats = self.history.get_overall_statistics()

        self.total_executions.setText(
            f"Executions: {stats['total_executions']}"
        )

        self.total_tests.setText(
            f"Tests: {stats['total_tests']}"
        )

        self.passed_tests.setText(
            f"Passed: {stats['passed']}"
        )

        self.failed_tests.setText(
            f"Failed: {stats['failed']}"
        )

        self.skipped_tests.setText(
            f"Skipped: {stats['skipped']}"
        )

    def _load_execution_history(self):

        executions = self.history.get_execution_history()

        self.history_table.setRowCount(0)

        for execution in executions:

            row = self.history_table.rowCount()
            self.history_table.insertRow(row)

            values = [
                execution["suite_name"],
                execution["execution_id"],
                execution["start_time"],
                execution["total"],
                execution["passed"],
                execution["failed"],
                execution["exit_code"]
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.history_table.setItem(row, column, item)

            # Store execution ID for retrieving individual results.
            self.history_table.item(row, 1).setData(
                Qt.ItemDataRole.UserRole,
                execution["execution_id"]
            )

    def _load_selected_execution(self):

        selected_rows = self.history_table.selectionModel().selectedRows()

        if not selected_rows:
            return

        row = selected_rows[0].row()

        execution_id = self.history_table.item(row, 1).data(
            Qt.ItemDataRole.UserRole
        )

        results = self.history.get_test_results(execution_id)

        self.results_table.setRowCount(0)

        for result in results:

            result_row = self.results_table.rowCount()
            self.results_table.insertRow(result_row)

            values = [
                result["test_name"],
                result["status"],
                f"{result['duration']:.4f}",
                result["details"]
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                self.results_table.setItem(
                    result_row,
                    column,
                    item
                )

    def _update_delete_button(self):

        has_selection = bool(
            self.history_table.selectionModel().selectedRows()
        )

        self.delete_selected_button.setEnabled(has_selection)

    def _delete_selected_execution(self):

        selected_rows = self.history_table.selectionModel().selectedRows()

        if not selected_rows:
            return

        execution_ids = []

        for selected_row in selected_rows:
            row = selected_row.row()

            execution_id = self.history_table.item(row, 1).data(
                Qt.ItemDataRole.UserRole
            )

            execution_ids.append(execution_id)

        confirmation = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Delete {len(execution_ids)} selected executions and their test results?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:

            for execution_id in execution_ids:
                self.history.delete_execution(execution_id)

            self.results_table.setRowCount(0)
            self.refresh_history()

    def _delete_all_executions(self):

        confirmation = QMessageBox.question(
            self,
            "Confirm Delete All",
            "Are you sure you want to delete ALL execution history and test results?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:
            self.history.delete_all_executions()

            self.results_table.setRowCount(0)

            self.refresh_history()
