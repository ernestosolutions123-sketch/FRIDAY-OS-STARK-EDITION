import sys
import platform
import requests
import psutil
import sounddevice as sd

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QTabWidget,
    QFrame
)
from PySide6.QtCore import Qt


class StarkSettings(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK SETTINGS")
        self.resize(850, 600)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #101820;
                color: white;
                font-family: Arial;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0078D7;
                color: white;
                padding: 10px;
                border-radius: 5px;
            }
            QTabWidget::pane {
                border: 1px solid #303C46;
            }
            QTabBar::tab {
                background: #1B2833;
                padding: 12px;
                color: white;
            }
            QTabBar::tab:selected {
                background: #0078D7;
            }
        """)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.create_appearance_tab()
        self.create_system_tab()
        self.create_ai_tab()
        self.create_audio_tab()
        self.create_about_tab()

    def create_appearance_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("STARK INTERFACE"))
        layout.addWidget(QLabel("F.R.I.D.A.Y. OS - STARK EDITION"))
        layout.addStretch()

        self.tabs.addTab(widget, "APPEARANCE")

    def create_system_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("SYSTEM INFORMATION"))

        self.system_info = QLabel()
        self.system_info.setWordWrap(True)
        layout.addWidget(self.system_info)

        refresh = QPushButton("REFRESH SYSTEM INFO")
        refresh.clicked.connect(self.update_system_info)
        layout.addWidget(refresh)

        layout.addStretch()

        self.tabs.addTab(widget, "SYSTEM")
        self.update_system_info()

    def update_system_info(self):
        memory = psutil.virtual_memory()

        disk_path = "C:\\" if platform.system() == "Windows" else "/"
        disk = psutil.disk_usage(disk_path)

        info = f"""
OPERATING SYSTEM: {platform.system()} {platform.release()}

PROCESSOR: {platform.processor()}

ARCHITECTURE: {platform.machine()}

CPU CORES: {psutil.cpu_count(logical=False)}

RAM TOTAL: {memory.total / (1024 ** 3):.2f} GB

RAM AVAILABLE: {memory.available / (1024 ** 3):.2f} GB

DISK TOTAL: {disk.total / (1024 ** 3):.2f} GB

DISK FREE: {disk.free / (1024 ** 3):.2f} GB
"""
        self.system_info.setText(info)

    def create_ai_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("F.R.I.D.A.Y. AI CORE"))
        layout.addWidget(QLabel("OLLAMA CONNECTION"))

        self.ollama_status = QLabel("STATUS: NOT CHECKED")
        layout.addWidget(self.ollama_status)

        button = QPushButton("CHECK OLLAMA")
        button.clicked.connect(self.check_ollama)
        layout.addWidget(button)

        layout.addStretch()

        self.tabs.addTab(widget, "AI CORE")

    def check_ollama(self):
        try:
            response = requests.get(
                "http://127.0.0.1:11434/api/tags",
                timeout=3
            )

            if response.status_code == 200:
                self.ollama_status.setText("STATUS: CONNECTED")
            else:
                self.ollama_status.setText("STATUS: ERROR")

        except requests.RequestException:
            self.ollama_status.setText("STATUS: OFFLINE")

    def create_audio_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("AUDIO CONFIGURATION"))

        self.audio_info = QLabel("Audio devices not detected.")
        self.audio_info.setWordWrap(True)
        layout.addWidget(self.audio_info)

        button = QPushButton("DETECT AUDIO DEVICES")
        button.clicked.connect(self.detect_audio)
        layout.addWidget(button)

        layout.addStretch()

        self.tabs.addTab(widget, "AUDIO")

    def detect_audio(self):
        try:
            devices = sd.query_devices()

            if not devices:
                self.audio_info.setText("No audio devices found.")
                return

            result = ""

            for index, device in enumerate(devices):
                result += (
                    f"{index}: {device['name']}\n"
                )

            self.audio_info.setText(result)

        except Exception as error:
            self.audio_info.setText(
                f"Audio detection error: {error}"
            )

    def create_about_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("F.R.I.D.A.Y. OS"))
        layout.addWidget(QLabel("STARK EDITION 1.0"))
        layout.addWidget(QLabel("Developed by Anthony Stark"))
        layout.addWidget(QLabel("Powered by Python and PySide6"))

        layout.addStretch()

        self.tabs.addTab(widget, "ABOUT")


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = StarkSettings()
    window.show()

    sys.exit(app.exec())