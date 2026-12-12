import sys
import platform
import requests
import psutil
import sounddevice as sd

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QFrame,
    QTabWidget, QTextEdit
)


class StarkSettings(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK SETTINGS")
        self.resize(900, 700)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #06111c;
                color: #d9f6ff;
                font-family: Segoe UI;
            }

            QTabWidget::pane {
                border: 1px solid #087fa5;
                background-color: #0b1c2b;
            }

            QTabBar::tab {
                background-color: #102638;
                color: #bcefff;
                padding: 13px;
                border: 1px solid #087fa5;
            }

            QTabBar::tab:selected {
                background-color: #12445c;
                color: #00d9ff;
            }

            QPushButton {
                background-color: #102638;
                color: #00d9ff;
                border: 1px solid #087fa5;
                border-radius: 7px;
                padding: 10px;
            }

            QPushButton:hover {
                background-color: #12445c;
            }

            QTextEdit {
                background-color: #091725;
                border: 1px solid #087fa5;
                color: #d9f6ff;
                padding: 10px;
            }
        """)

        self.build_interface()

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(25, 25, 25, 25)

        title = QLabel("STARK SETTINGS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 29px;
            font-weight: bold;
            color: #00d9ff;
        """)

        subtitle = QLabel("SYSTEM CONFIGURATION CENTER")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        self.tabs.addTab(self.appearance_tab(), "APPEARANCE")
        self.tabs.addTab(self.system_tab(), "SYSTEM")
        self.tabs.addTab(self.ai_tab(), "AI CORE")
        self.tabs.addTab(self.audio_tab(), "AUDIO")
        self.tabs.addTab(self.about_tab(), "ABOUT")

        layout.addWidget(self.tabs)

    def create_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        return page, layout

    def appearance_tab(self):

        page, layout = self.create_page()

        title = QLabel("VISUAL CONFIGURATION")
        title.setStyleSheet(
            "font-size: 19px; color: #00d9ff; font-weight: bold;"
        )

        description = QLabel(
            "STARK EDITION interface configuration."
        )

        theme = QLabel("ACTIVE THEME: STARK DARK / CYAN")
        theme.setStyleSheet("font-size: 16px;")

        colors = QLabel(
            "BACKGROUND: DARK BLUE\n"
            "ACCENT: CYAN\n"
            "INTERFACE: STARK INDUSTRIES"
        )

        colors.setStyleSheet(
            "background-color: #102638; padding: 20px;"
        )

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(theme)
        layout.addWidget(colors)
        layout.addStretch()

        return page

    def system_tab(self):

        page, layout = self.create_page()

        title = QLabel("SYSTEM INFORMATION")
        title.setStyleSheet(
            "font-size: 19px; color: #00d9ff; font-weight: bold;"
        )

        self.system_info = QTextEdit()
        self.system_info.setReadOnly(True)

        refresh = QPushButton("REFRESH SYSTEM INFORMATION")
        refresh.clicked.connect(self.update_system_info)

        layout.addWidget(title)
        layout.addWidget(self.system_info)
        layout.addWidget(refresh)

        self.update_system_info()

        return page

    def update_system_info(self):

        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")

        information = (
            f"OPERATING SYSTEM: {platform.system()} "
            f"{platform.release()}\n\n"
            f"COMPUTER: {platform.node()}\n\n"
            f"PROCESSOR: {platform.processor()}\n\n"
            f"ARCHITECTURE: {platform.machine()}\n\n"
            f"CPU CORES: {psutil.cpu_count(logical=False)} PHYSICAL\n"
            f"LOGICAL CORES: {psutil.cpu_count(logical=True)}\n\n"
            f"TOTAL RAM: {memory.total / (1024**3):.2f} GB\n"
            f"AVAILABLE RAM: {memory.available / (1024**3):.2f} GB\n\n"
            f"DISK TOTAL: {disk.total / (1024**3):.2f} GB\n"
            f"DISK FREE: {disk.free / (1024**3):.2f} GB"
        )

        self.system_info.setText(information)

    def ai_tab(self):

        page, layout = self.create_page()

        title = QLabel("ARTIFICIAL INTELLIGENCE CORE")
        title.setStyleSheet(
            "font-size: 19px; color: #00d9ff; font-weight: bold;"
        )

        description = QLabel(
            "LOCAL AI ENGINE: OLLAMA\n"
            "MODEL: qwen2.5:3b"
        )

        self.ai_status = QLabel("CONNECTION: NOT CHECKED")

        check = QPushButton("CHECK OLLAMA CONNECTION")
        check.clicked.connect(self.check_ollama)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.ai_status)
        layout.addWidget(check)
        layout.addStretch()

        return page

    def check_ollama(self):

        try:
            response = requests.get(
                "http://127.0.0.1:11434/api/tags",
                timeout=3
            )

            response.raise_for_status()

            models = response.json().get("models", [])
            model_names = [
                model.get("name", "") for model in models
            ]

            if any("qwen2.5:3b" in name for name in model_names):
                self.ai_status.setText(
                    "CONNECTION: ONLINE\nMODEL: qwen2.5:3b AVAILABLE"
                )
            else:
                self.ai_status.setText(
                    "CONNECTION: ONLINE\nMODEL: qwen2.5:3b NOT FOUND"
                )

        except requests.RequestException:
            self.ai_status.setText(
                "CONNECTION: OFFLINE\nOLLAMA NOT RESPONDING"
            )

    def audio_tab(self):

        page, layout = self.create_page()

        title = QLabel("AUDIO CONFIGURATION")
        title.setStyleSheet(
            "font-size: 19px; color: #00d9ff; font-weight: bold;"
        )

        self.audio_info = QTextEdit()
        self.audio_info.setReadOnly(True)

        refresh = QPushButton("DETECT AUDIO DEVICES")
        refresh.clicked.connect(self.detect_audio)

        layout.addWidget(title)
        layout.addWidget(self.audio_info)
        layout.addWidget(refresh)

        self.detect_audio()

        return page

    def detect_audio(self):

        try:
            devices = sd.query_devices()

            information = ""

            for index, device in enumerate(devices):
                information += (
                    f"DEVICE {index}: {device['name']}\n"
                    f"INPUT CHANNELS: {device['max_input_channels']}\n"
                    f"OUTPUT CHANNELS: {device['max_output_channels']}\n"
                    "------------------------------\n"
                )

            self.audio_info.setText(
                information if information else "NO AUDIO DEVICES FOUND"
            )

        except Exception as error:
            self.audio_info.setText(
                f"AUDIO ERROR: {error}"
            )

    def about_tab(self):

        page, layout = self.create_page()

        title = QLabel("F.R.I.D.A.Y. OS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 30px;
            font-weight: bold;
            color: #00d9ff;
        """)

        information = QLabel(
            "STARK EDITION 1.0\n\n"
            "PERSONAL AI DESKTOP ENVIRONMENT\n\n"
            "POWERED BY PYTHON, PYSide6 AND OLLAMA\n\n"
            "CREATED BY ANTHONY STARK\n\n"
            "STARK INDUSTRIES"
        )

        information.setAlignment(Qt.AlignmentFlag.AlignCenter)
        information.setStyleSheet("font-size: 15px;")

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(information)
        layout.addStretch()

        return page


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = StarkSettings()
    window.show()

    sys.exit(app.exec())