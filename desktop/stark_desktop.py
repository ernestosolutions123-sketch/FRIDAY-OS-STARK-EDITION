import sys
from datetime import datetime

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QFrame,
    QGridLayout, QMenu
)

from desktop.ai_window import FridayWindow
from desktop.store_window import StarkStore
from desktop.file_manager import StarkFileManager
from desktop.arc_reactor import ArcReactorWindow
from desktop.system_monitor import SystemMonitor
from desktop.settings_window import StarkSettings
from desktop.terminal_window import StarkTerminal


class StarkDesktop(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("F.R.I.D.A.Y. OS — STARK EDITION")
        self.resize(1350, 850)

        # APPLICATION WINDOWS
        self.ai_window = None
        self.store_window = None
        self.file_manager = None
        self.arc_window = None
        self.monitor_window = None
        self.settings_window = None
        self.terminal_window = None
        self.start_menu = None

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #07111d;
                color: #d9f6ff;
                font-family: Segoe UI;
            }

            QPushButton {
                background-color: #102638;
                color: #bcefff;
                border: 1px solid #087fa5;
                border-radius: 7px;
                padding: 10px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #12445c;
                border: 1px solid #00d9ff;
            }
        """)

        self.build_interface()

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # HEADER
        header = QFrame()
        header.setFixedHeight(65)
        header.setStyleSheet("""
            background-color: #0b1c2b;
            border-bottom: 1px solid #087fa5;
        """)

        header_layout = QHBoxLayout(header)

        title = QLabel("STARK INDUSTRIES")
        title.setStyleSheet("""
            font-size: 21px;
            font-weight: bold;
            color: #00d9ff;
        """)

        version = QLabel("F.R.I.D.A.Y. OS | VERSION 1.0")

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(version)

        main_layout.addWidget(header)

        # BODY
        body = QHBoxLayout()
        body.setSpacing(0)

        # SIDEBAR
        sidebar = QFrame()
        sidebar.setFixedWidth(235)
        sidebar.setStyleSheet("""
            background-color: #091725;
            border-right: 1px solid #087fa5;
        """)

        sidebar_layout = QVBoxLayout(sidebar)

        side_title = QLabel("NAVIGATION")
        side_title.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #00d9ff;
        """)

        sidebar_layout.addWidget(side_title)

        sidebar_buttons = [
            ("STARK START", self.toggle_start_menu),
            ("F.R.I.D.A.Y. AI", self.open_friday),
            ("STARK STORE", self.open_store),
            ("FILE MANAGER", self.open_file_manager),
            ("ARC REACTOR", self.open_arc),
            ("SYSTEM MONITOR", self.open_monitor),
            ("SETTINGS", self.open_settings),
            ("STARK TERMINAL", self.open_terminal)
        ]

        for name, function in sidebar_buttons:
            button = QPushButton(name)
            button.clicked.connect(function)
            sidebar_layout.addWidget(button)

        sidebar_layout.addStretch()
        body.addWidget(sidebar)

        # DESKTOP AREA
        self.desktop_area = QWidget()

        desktop_layout = QVBoxLayout(self.desktop_area)
        desktop_layout.setContentsMargins(30, 25, 30, 25)

        welcome = QLabel("WELCOME BACK, TONY")
        welcome.setStyleSheet("""
            font-size: 30px;
            font-weight: bold;
            color: #00d9ff;
        """)

        subtitle = QLabel(
            "STARK EDITION — PERSONAL WORKSTATION"
        )

        subtitle.setStyleSheet("color: #80b9cc;")

        desktop_layout.addWidget(welcome)
        desktop_layout.addWidget(subtitle)

        status = QLabel(
            "SYSTEM STATUS: ONLINE | AI CORE: READY"
        )

        status.setStyleSheet("""
            background-color: #102638;
            padding: 12px;
            border: 1px solid #087fa5;
            border-radius: 7px;
        """)

        desktop_layout.addWidget(status)

        apps_title = QLabel("APPLICATIONS")
        apps_title.setStyleSheet("""
            font-size: 19px;
            font-weight: bold;
            color: #00d9ff;
        """)

        desktop_layout.addWidget(apps_title)

        # APPLICATION GRID
        grid = QGridLayout()
        grid.setSpacing(15)

        applications = [
            ("F.R.I.D.A.Y. AI", "Artificial Intelligence", self.open_friday),
            ("STARK STORE", "Application Center", self.open_store),
            ("FILE MANAGER", "Manage your files", self.open_file_manager),
            ("ARC REACTOR", "Energy Core Simulation", self.open_arc),
            ("SYSTEM MONITOR", "Hardware Diagnostics", self.open_monitor),
            ("SETTINGS", "System Configuration", self.open_settings),
            ("STARK TERMINAL", "Command Interface", self.open_terminal)
        ]

        for index, (name, description, function) in enumerate(applications):

            card = QPushButton(
                f"{name}\n\n{description}"
            )

            card.setMinimumHeight(115)

            card.setStyleSheet("""
                QPushButton {
                    background-color: #0c2030;
                    border: 1px solid #087fa5;
                    border-radius: 10px;
                    padding: 15px;
                    font-size: 15px;
                    font-weight: bold;
                    text-align: left;
                }

                QPushButton:hover {
                    background-color: #12384c;
                    border: 1px solid #00d9ff;
                }
            """)

            card.clicked.connect(function)

            grid.addWidget(card, index // 3, index % 3)

        desktop_layout.addLayout(grid)
        desktop_layout.addStretch()

        body.addWidget(self.desktop_area)
        main_layout.addLayout(body)

        # TASKBAR
        taskbar = QFrame()
        taskbar.setFixedHeight(55)
        taskbar.setStyleSheet("""
            background-color: #0b1c2b;
            border-top: 1px solid #087fa5;
        """)

        taskbar_layout = QHBoxLayout(taskbar)

        start_button = QPushButton("STARK START")
        start_button.setFixedWidth(145)
        start_button.clicked.connect(self.toggle_start_menu)

        self.clock = QLabel()

        taskbar_layout.addWidget(start_button)
        taskbar_layout.addStretch()
        taskbar_layout.addWidget(self.clock)

        main_layout.addWidget(taskbar)

        # CLOCK
        self.update_clock()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)

    # CLOCK

    def update_clock(self):
        self.clock.setText(
            datetime.now().strftime("%d/%m/%Y | %H:%M:%S")
        )

    # START MENU

    def toggle_start_menu(self):

        if self.start_menu is not None:
            if self.start_menu.isVisible():
                self.start_menu.hide()
                return

        self.start_menu = QMenu(self)

        self.start_menu.setStyleSheet("""
            QMenu {
                background-color: #0b1c2b;
                color: #d9f6ff;
                border: 1px solid #00bfff;
                padding: 8px;
            }

            QMenu::item {
                padding: 10px 30px;
            }

            QMenu::item:selected {
                background-color: #12445c;
            }
        """)

        applications = [
            ("F.R.I.D.A.Y. AI", self.open_friday),
            ("STARK STORE", self.open_store),
            ("FILE MANAGER", self.open_file_manager),
            ("ARC REACTOR", self.open_arc),
            ("SYSTEM MONITOR", self.open_monitor),
            ("SETTINGS", self.open_settings),
            ("STARK TERMINAL", self.open_terminal)
        ]

        for name, function in applications:
            action = self.start_menu.addAction(name)
            action.triggered.connect(function)

        position = self.mapToGlobal(
            self.rect().bottomLeft()
        )

        self.start_menu.popup(position)

    # APPLICATION LAUNCHER

    def show_application(self, attribute, window_class):

        window = getattr(self, attribute)

        if window is None:
            window = window_class()
            setattr(self, attribute, window)

        window.show()
        window.raise_()
        window.activateWindow()

    # APPLICATIONS

    def open_friday(self):
        self.show_application("ai_window", FridayWindow)

    def open_store(self):
        self.show_application("store_window", StarkStore)

    def open_file_manager(self):
        self.show_application("file_manager", StarkFileManager)

    def open_arc(self):
        self.show_application("arc_window", ArcReactorWindow)

    def open_monitor(self):
        self.show_application("monitor_window", SystemMonitor)

    def open_settings(self):
        self.show_application("settings_window", StarkSettings)

    def open_terminal(self):
        self.show_application("terminal_window", StarkTerminal)


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = StarkDesktop()
    window.show()

    sys.exit(app.exec())