
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QGridLayout,
)


class StatCard(QFrame):

    def __init__(self, title, value, color):
        super().__init__()

        self.setObjectName("stat_card")

        layout = QVBoxLayout(self)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("stat_title")

        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("stat_value")
        self.value_label.setStyleSheet(f"color: {color};")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def update_value(self, value):
        self.value_label.setText(str(value))


class Dashboard(QWidget):

    def __init__(self):
        super().__init__()

        self._setup_ui()

    def _setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(35, 30, 35, 30)
        main_layout.setSpacing(20)

        # Header
        heading = QLabel("Dashboard")
        heading.setObjectName("page_heading")

        description = QLabel(
            "Embedded Systems Verification & Validation Overview"
        )
        description.setObjectName("page_description")

        main_layout.addWidget(heading)
        main_layout.addWidget(description)

        # Statistics
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        self.total_card = StatCard("TOTAL TESTS", 0, "#63b3ed")
        self.passed_card = StatCard("PASSED", 0, "#48bb78")
        self.failed_card = StatCard("FAILED", 0, "#fc8181")
        self.pending_card = StatCard("NOT EXECUTED", 0, "#ecc94b")

        stats_layout.addWidget(self.total_card, 0, 0)
        stats_layout.addWidget(self.passed_card, 0, 1)
        stats_layout.addWidget(self.failed_card, 0, 2)
        stats_layout.addWidget(self.pending_card, 0, 3)

        main_layout.addLayout(stats_layout)

        # Lower dashboard sections
        content_layout = QHBoxLayout()
        content_layout.setSpacing(15)

        recent_frame = self._create_section(
            "Recent Executions",
            "No test executions available yet."
        )

        device_frame = self._create_section(
            "Device Status",
            "No device connected."
        )

        content_layout.addWidget(recent_frame, 2)
        content_layout.addWidget(device_frame, 1)

        main_layout.addLayout(content_layout)
        main_layout.addStretch()

    def _create_section(self, title, message):

        frame = QFrame()
        frame.setObjectName("dashboard_section")

        layout = QVBoxLayout(frame)

        heading = QLabel(title)
        heading.setObjectName("section_heading")

        description = QLabel(message)
        description.setObjectName("section_description")

        layout.addWidget(heading)
        layout.addWidget(description)
        layout.addStretch()

        return frame
