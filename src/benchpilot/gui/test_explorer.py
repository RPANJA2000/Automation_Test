
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QAbstractItemView,
    QInputDialog,
)

from PySide6.QtCore import Qt, Signal

from benchpilot.core.test_discovery import TestDiscovery
from benchpilot.core.execution_suite_manager import ExecutionSuiteManager


class TestExplorer(QWidget):

    suite_created = Signal(dict)
    direct_execution_requested = Signal(list)

    def __init__(self):
        super().__init__()

        self.discovery = TestDiscovery()
        self.suite_manager = ExecutionSuiteManager()

        self._setup_ui()
        self.refresh_tree()

    def _setup_ui(self):

        layout = QVBoxLayout(self)

        # Page heading
        heading = QLabel("Test Explorer")
        heading.setStyleSheet(
            "font-size: 35px; font-weight: bold;"
        )

        layout.addWidget(heading)

        # Description and refresh button
        toolbar = QHBoxLayout()

        description = QLabel(
            "Browse available modules, test files and test cases."
        )

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_tree)

        toolbar.addWidget(description)
        toolbar.addStretch()
        toolbar.addWidget(self.refresh_button)

        layout.addLayout(toolbar)

        # Test hierarchy
        self.test_tree = QTreeWidget()

        self.test_tree.itemChanged.connect(
            self._on_tree_item_changed
        )

        self.test_tree.setHeaderLabels([
            "Test Structure",
            "Type"
        ])

        self.test_tree.setColumnWidth(0, 500)

        self.test_tree.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )

        self.test_tree.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.test_tree.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.test_tree.setStyleSheet("""
            QTreeWidget {
                background-color: #20242d;
                color: #e6e9ef;
                border: 1px solid #353b48;
                border-radius: 8px;
                font-size: 14px;
                padding: 8px;
                outline: none;
            }

            QTreeWidget::item {
                min-height: 34px;
                padding: 5px;
                border-radius: 5px;
            }

            QTreeWidget::item:hover {
                background-color: #303746;
            }

            QTreeWidget::item:selected {
                background-color: #355b91;
                color: white;
            }

            QHeaderView::section {
                background-color: #292f3a;
                color: #e6e9ef;
                padding: 8px;
                border: none;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton {
                background-color: #355b91;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 18px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #426fae;
            }

            QPushButton:disabled {
                background-color: #353b48;
                color: #858b98;
            }
        """)

        layout.addWidget(self.test_tree)

        # Selection information
        self.selection_label = QLabel("No tests selected")
        layout.addWidget(self.selection_label)

        # Execution controls
        button_layout = QHBoxLayout()

        self.create_suite_button = QPushButton("Create Suite")
        self.create_suite_button.clicked.connect(
            self._create_selected_suite
        )

        self.run_direct_button = QPushButton("Run Directly")
        self.run_direct_button.clicked.connect(
            self._run_selected_directly
        )

        self.run_module_button = QPushButton("Run Module")
        self.run_module_button.clicked.connect(
            self._run_selected_module
        )
        self.run_all_button = QPushButton("Run All")
        self.run_all_button.clicked.connect(
            self._run_all_tests
        )

        button_layout.addWidget(self.create_suite_button)
        button_layout.addWidget(self.run_direct_button)
        button_layout.addWidget(self.run_module_button)
        button_layout.addWidget(self.run_all_button)

        layout.addLayout(button_layout)

        self.test_tree.itemSelectionChanged.connect(
            self._update_selection_info
        )

        self.create_suite_button.setEnabled(False)
        self.run_direct_button.setEnabled(False)
        self.run_module_button.setEnabled(False)

    def refresh_tree(self):

        self.test_tree.clear()

        modules = self.discovery.discover_modules()

        for module_name in modules:

            module_item = QTreeWidgetItem([
                module_name,
                "Module"
            ])

            self._make_checkable(module_item, parent_item=True)

            module_item.setData(
                0,
                Qt.ItemDataRole.UserRole,
                {
                    "type": "module",
                    "name": module_name
                }
            )

            self.test_tree.addTopLevelItem(module_item)

            test_files = self.discovery.discover_test_files(
                module_name
            )

            test_cases = self.discovery.discover_test_cases(
                module_name
            )

            for test_file in test_files:

                file_item = QTreeWidgetItem([
                    test_file.name,
                    "Test File"
                ])

                self._make_checkable(file_item, parent_item=True)

                file_item.setData(
                    0,
                    Qt.ItemDataRole.UserRole,
                    {
                        "type": "file",
                        "path": str(test_file)
                    }
                )

                module_item.addChild(file_item)

                for test in test_cases:

                    if Path(test["file"]).resolve() != test_file.resolve():
                        continue

                    test_item = QTreeWidgetItem([
                        test["name"],
                        "Test Case"
                    ])

                    self._make_checkable(test_item)

                    test_item.setData(
                        0,
                        Qt.ItemDataRole.UserRole,
                        {
                            "type": "test",
                            "node_id": test["node_id"],
                            "file": test["file"]
                        }
                    )

                    file_item.addChild(test_item)

            module_item.setExpanded(True)

        self.test_tree.resizeColumnToContents(0)

        self._update_selection_info()

    def _update_selection_info(self):

        targets = self.get_selected_targets()

        self.selection_label.setText(
            f"{len(targets)} execution target(s) selected"
            if targets
            else "No tests selected"
        )

        self.create_suite_button.setEnabled(bool(targets))
        self.run_direct_button.setEnabled(bool(targets))

        selected_module = any(
            target["type"] == "module"
            for target in targets
        )

        self.run_module_button.setEnabled(selected_module)

    def get_selected_targets(self):

        targets = []

        def collect_targets(item):

            item_data = item.data(
                0,
                Qt.ItemDataRole.UserRole
            )

            if not item_data:
                return

            if item.checkState(0) == Qt.CheckState.Checked:

                if item_data["type"] == "module":
                    targets.append({
                        "type": "module",
                        "name": item_data["name"]
                    })

                elif item_data["type"] == "file":
                    targets.append({
                        "type": "file",
                        "path": item_data["path"]
                    })

                elif item_data["type"] == "test":
                    targets.append({
                        "type": "test",
                        "node_id": item_data["node_id"]
                    })

                return

            for index in range(item.childCount()):
                collect_targets(item.child(index))

        for index in range(self.test_tree.topLevelItemCount()):
            collect_targets(self.test_tree.topLevelItem(index))

        return targets

    def _make_checkable(self, item, parent_item=False):

        flags = item.flags() | Qt.ItemFlag.ItemIsUserCheckable

        if parent_item:
            flags |= Qt.ItemFlag.ItemIsAutoTristate

        item.setFlags(flags)

        item.setCheckState(
            0,
            Qt.CheckState.Unchecked
        )

    def _on_tree_item_changed(self, item, column):

        self._update_selection_info()

    def _create_selected_suite(self):

        targets = self.get_selected_targets()

        if not targets:
            return

        suite_name, accepted = QInputDialog.getText(
            self,
            "Create Execution Suite",
            "Enter execution suite name:"
        )

        if not accepted:
            return

        if not suite_name.strip():
            self.selection_label.setText(
                "Suite name cannot be empty."
            )
            return

        try:
            suite = self.suite_manager.create_suite(
                suite_name,
                targets
            )

            self.suite_created.emit(suite)

            self.selection_label.setText(
                f"Suite '{suite['name']}' created successfully."
            )

        except Exception as exc:
            self.selection_label.setText(
                f"Failed to create suite: {exc}"
            )

    def _run_selected_directly(self):

        targets = self.get_selected_targets()

        if not targets:
            self.selection_label.setText(
                "Please select at least one test target."
            )
            return

        self.direct_execution_requested.emit(targets)

    def _run_selected_module(self):

        targets = [
            target
            for target in self.get_selected_targets()
            if target["type"] == "module"
        ]

        if not targets:
            self.selection_label.setText(
                "Please select a module first."
            )
            return

        self.direct_execution_requested.emit(targets)

    def _run_all_tests(self):

        targets = [
            {
                "type": "file",
                "path": "tests/"
            }
        ]

        self.direct_execution_requested.emit(targets)
