
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QStackedWidget,
)
from PySide6.QtCore import Qt
from benchpilot.gui.dashboard import Dashboard
from PySide6.QtCore import QThread
from benchpilot.gui.execution_view import ExecutionView
from benchpilot.core.execution_worker import ExecutionWorker
from benchpilot.gui.report_view import ReportView
from benchpilot.gui.test_explorer import TestExplorer
from benchpilot.core.test_discovery import TestDiscovery


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("BenchPilot | Embedded V&V")
        self.setMinimumSize(1200, 750)
        self.execution_thread = None
        self.execution_worker = None
        self._setup_ui()
        self._apply_theme()

    def _setup_ui(self):

        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = self._create_sidebar()

        # Main content area
        self.pages = QStackedWidget()
        self.dashboard = Dashboard()
        self.pages.addWidget(self.dashboard)

        self.test_explorer = TestExplorer()
        self.pages.addWidget(self.test_explorer)

        self.execution_view = ExecutionView()
        self.test_explorer.suite_created.connect(
            self._on_suite_created
        )
        self.test_explorer.direct_execution_requested.connect(
            self._on_direct_execution_requested
        )
        self.pages.addWidget(self.execution_view)

        self.execution_view.run_button.clicked.connect(
            self._start_test_execution
        )

        self.report_view = ReportView()
        self.pages.addWidget(self.report_view)

        self.pages.addWidget(self._create_page(
            "Settings",
            "Settings",
            "Configure devices and framework settings."
        ))

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

        self.setCentralWidget(central_widget)

    def _on_suite_created(self, suite):

        self.execution_view.refresh_suites()

        self._change_page(2)

    def _create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 25, 15, 20)
        layout.setSpacing(10)

        logo = QLabel("BENCHPILOT")
        logo.setObjectName("logo")

        subtitle = QLabel("EMBEDDED V&V")
        subtitle.setObjectName("sidebar_subtitle")

        layout.addWidget(logo)
        layout.addWidget(subtitle)
        layout.addSpacing(30)

        self.nav_buttons = []

        navigation_items = [
            "Dashboard",
            "Test Explorer",
            "Execution",
            "Reports",
            "Settings",
        ]

        for index, item in enumerate(navigation_items):

            button = QPushButton(item)
            button.setObjectName("nav_button")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, i=index: self._change_page(i)
            )

            self.nav_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        version = QLabel("BenchPilot v0.1.0")
        version.setObjectName("version_label")
        layout.addWidget(version)

        self.nav_buttons[0].setChecked(True)

        return sidebar

    def _create_page(self, page_name, heading, description):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(15)

        page_heading = QLabel(heading)
        page_heading.setObjectName("page_heading")

        page_description = QLabel(description)
        page_description.setObjectName("page_description")

        layout.addWidget(page_heading)
        layout.addWidget(page_description)
        layout.addStretch()

        return page

    def _change_page(self, index):

        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

    def _resolve_targets(self, targets):

        discovery = TestDiscovery()
        resolved_targets = []

        for target in targets:

            if isinstance(target, str):
                resolved_targets.append(target)

            elif target["type"] == "module":
                resolved_targets.append(
                    str(discovery.get_module_test_path(target["name"]))
                )

            elif target["type"] == "file":
                resolved_targets.append(target["path"])

            elif target["type"] == "test":
                resolved_targets.append(target["node_id"])

        return resolved_targets

    def _start_test_execution(self):

        suite = self.execution_view.get_selected_suite()

        if not suite:
            self.execution_view.status_label.setText(
                "Please select an execution suite first."
            )
            return

        targets = self._resolve_targets(suite["targets"])

        self._start_execution(targets, suite["name"])

    def _start_execution(self, targets, execution_name):

        if self.execution_thread is not None:
            if self.execution_thread.isRunning():
                return

        if not targets:
            self.execution_view.status_label.setText(
                "No valid test targets selected."
            )
            return

        self.execution_view.reset_execution()
        self.execution_view.run_button.setEnabled(False)

        self.execution_view.status_label.setText(
            f"Running: {execution_name}"
        )

        self.execution_thread = QThread()
        self.execution_worker = ExecutionWorker(
            targets,
            execution_name
        )

        self.execution_worker.moveToThread(self.execution_thread)

        self.execution_thread.started.connect(
            self.execution_worker.run
        )

        self.execution_worker.test_result.connect(
            self.execution_view.add_test_result
        )

        self.execution_worker.step_result.connect(
            self.execution_view.add_step_result
        )

        self.execution_worker.log_message.connect(
            self.execution_view.append_log
        )

        self.execution_worker.finished.connect(
            self._execution_completed
        )

        self.execution_worker.error.connect(
            self._execution_error
        )

        self.execution_worker.finished.connect(
            self.execution_thread.quit
        )

        self.execution_worker.error.connect(
            self.execution_thread.quit
        )

        self.execution_worker.finished.connect(
            self.execution_worker.deleteLater
        )

        self.execution_worker.error.connect(
            self.execution_worker.deleteLater
        )

        self.execution_thread.finished.connect(
            self._on_execution_thread_finished
        )

        self.execution_thread.finished.connect(
            self.execution_thread.deleteLater
        )

        self.execution_thread.start()

    def _on_direct_execution_requested(self, targets):

        resolved_targets = self._resolve_targets(targets)

        self._change_page(2)

        self._start_execution(
            resolved_targets,
            "Direct Execution"
        )

    def _execution_completed(self, results):

        self.execution_view.run_button.setEnabled(True)

        self.execution_view.status_label.setText(
            f"Execution completed: "
            f"{results['passed']} passed, "
            f"{results['failed']} failed, "
            f"{results['skipped']} skipped."
        )

        self.dashboard.total_card.update_value(
            results["total"]
        )

        self.dashboard.passed_card.update_value(
            results["passed"]
        )

        self.dashboard.failed_card.update_value(
            results["failed"]
        )

        self.dashboard.pending_card.update_value(
            results["skipped"]
        )
        self.report_view.refresh_history()

    def _on_execution_thread_finished(self):

        self.execution_thread = None
        self.execution_worker = None

    def _execution_error(self, message):

        self.execution_view.run_button.setEnabled(True)

        self.execution_view.status_label.setText(
            f"Execution error: {message}"
        )

    def _apply_theme(self):

        self.setStyleSheet("""
            QMainWindow {
                background-color: #15191f;
            }

            #sidebar {
                background-color: #1d232c;
                border-right: 1px solid #303844;
            }

            #logo {
                color: #e8edf5;
                font-size: 23px;
                font-weight: bold;
            }

            #sidebar_subtitle {
                color: #7f91a8;
                font-size: 10px;
                letter-spacing: 2px;
            }

            #nav_button {
                color: #aab6c5;
                background-color: transparent;
                border: none;
                border-radius: 6px;
                padding: 12px;
                text-align: left;
                font-size: 14px;
            }

            #nav_button:hover {
                background-color: #2b3441;
                color: #ffffff;
            }

            #nav_button:checked {
                background-color: #263e57;
                color: #63b3ed;
                font-weight: bold;
            }

            #page_heading {
                color: #e8edf5;
                font-size: 27px;
                font-weight: bold;
            }

            #page_description {
                color: #8c9bad;
                font-size: 14px;
            }

            #version_label {
                color: #64748b;
                font-size: 11px;
            }
            #stat_card {
                background-color: #1d232c;
                border: 1px solid #303844;
                border-radius: 10px;
            }
            
            #stat_title {
                color: #8c9bad;
                font-size: 11px;
                font-weight: bold;
            }
            
            #stat_value {
                font-size: 30px;
                font-weight: bold;
            }
            
            #dashboard_section {
                background-color: #1d232c;
                border: 1px solid #303844;
                border-radius: 10px;
                min-height: 250px;
            }
            
            #section_heading {
                color: #e8edf5;
                font-size: 17px;
                font-weight: bold;
            }
            
            #section_description {
                color: #8c9bad;
                font-size: 13px;
            }
            #run_button {
                background-color: #2563a6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            
            #run_button:hover {
                background-color: #3079c2;
            }
            
            #run_button:disabled {
                background-color: #465363;
                color: #aab6c5;
            }
        """)
