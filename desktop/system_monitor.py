import sys
import platform
import psutil

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QFrame
)
from PySide6.QtCore import QTimer


class SystemMonitor(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK SYSTEM MONITOR")
        self.resize(650, 500)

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

            QProgressBar {
                border: 1px solid #303C46;
                border-radius: 5px;
                background-color: #1B2833;
                text-align: center;
                color: white;
                height: 22px;
            }

            QProgressBar::chunk {
                background-color: #0078D7;
                border-radius: 5px;
            }

            QPushButton {
                background-color: #0078D7;
                color: white;
                padding: 10px;
                border-radius: 5px;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        title = QLabel("STARK SYSTEM MONITOR")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        self.cpu_label = QLabel("CPU: 0%")
        self.cpu_bar = QProgressBar()

        self.ram_label = QLabel("RAM: 0%")
        self.ram_bar = QProgressBar()

        self.disk_label = QLabel("DISK: 0%")
        self.disk_bar = QProgressBar()

        layout.addWidget(self.cpu_label)
        layout.addWidget(self.cpu_bar)

        layout.addWidget(self.ram_label)
        layout.addWidget(self.ram_bar)

        layout.addWidget(self.disk_label)
        layout.addWidget(self.disk_bar)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(separator)

        self.system_info = QLabel()
        self.system_info.setWordWrap(True)
        layout.addWidget(self.system_info)

        refresh_button = QPushButton("REFRESH")
        refresh_button.clicked.connect(self.update_monitor)
        layout.addWidget(refresh_button)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_monitor)
        self.timer.start(1000)

        self.update_monitor()

    def update_monitor(self):

        cpu = psutil.cpu_percent(interval=None)
        memory = psutil.virtual_memory()

        disk_path = "C:\\" if platform.system() == "Windows" else "/"
        disk = psutil.disk_usage(disk_path)

        self.cpu_bar.setValue(int(cpu))
        self.ram_bar.setValue(int(memory.percent))
        self.disk_bar.setValue(int(disk.percent))

        self.cpu_label.setText(f"CPU USAGE: {cpu:.1f}%")
        self.ram_label.setText(f"RAM USAGE: {memory.percent:.1f}%")
        self.disk_label.setText(f"DISK USAGE: {disk.percent:.1f}%")

        info = f"""
OPERATING SYSTEM: {platform.system()} {platform.release()}

PROCESSOR: {platform.processor()}

ARCHITECTURE: {platform.machine()}

CPU CORES: {psutil.cpu_count(logical=False)}

RAM TOTAL: {memory.total / (1024 ** 3):.2f} GB

DISK TOTAL: {disk.total / (1024 ** 3):.2f} GB

DISK FREE: {disk.free / (1024 ** 3):.2f} GB

SYSTEM BOOT TIME: {psutil.boot_time()}
"""

        self.system_info.setText(info)


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SystemMonitor()
    window.show()

    sys.exit(app.exec())