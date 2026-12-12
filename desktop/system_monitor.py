import sys
import platform
import psutil

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QFrame, QProgressBar
)


class SystemMonitor(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK SYSTEM MONITOR")
        self.resize(850, 650)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #06111c;
                color: #d9f6ff;
                font-family: Segoe UI;
            }

            QLabel {
                color: #d9f6ff;
            }

            QFrame {
                background-color: #0b2030;
                border: 1px solid #087fa5;
                border-radius: 9px;
            }

            QProgressBar {
                background-color: #102638;
                border: 1px solid #087fa5;
                border-radius: 5px;
                height: 17px;
                text-align: center;
                color: white;
            }

            QProgressBar::chunk {
                background-color: #00cfff;
                border-radius: 4px;
            }
        """)

        self.build_interface()

        psutil.cpu_percent(interval=None)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_monitor)
        self.timer.start(1000)

        self.update_monitor()

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("STARK SYSTEM MONITOR")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #00d9ff;
        """)

        subtitle = QLabel("REAL-TIME HARDWARE DIAGNOSTICS")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #6baac0;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.cpu_card = self.create_card("PROCESSOR")
        self.ram_card = self.create_card("MEMORY")
        self.disk_card = self.create_card("STORAGE")

        layout.addWidget(self.cpu_card)
        layout.addWidget(self.ram_card)
        layout.addWidget(self.disk_card)

        self.system_info = QLabel()
        self.system_info.setStyleSheet("""
            background-color: #0b2030;
            border: 1px solid #087fa5;
            border-radius: 8px;
            padding: 15px;
            color: #80cde0;
            font-size: 12px;
        """)

        layout.addWidget(self.system_info)

        footer = QLabel("STARK INDUSTRIES | HARDWARE MONITOR")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #426d80;")

        layout.addStretch()
        layout.addWidget(footer)

    def create_card(self, title):

        card = QFrame()
        card.setMinimumHeight(115)

        box = QVBoxLayout(card)

        heading = QLabel(title)
        heading.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #00d9ff;
            border: none;
        """)

        value = QLabel("0%")
        value.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            border: none;
        """)

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)

        box.addWidget(heading)
        box.addWidget(value)
        box.addWidget(bar)

        card.value_label = value
        card.progress_bar = bar

        return card

    def update_monitor(self):

        # CPU
        cpu = psutil.cpu_percent(interval=None)

        self.cpu_card.value_label.setText(
            f"{cpu:.1f}%"
        )

        self.cpu_card.progress_bar.setValue(
            int(cpu)
        )

        # RAM
        memory = psutil.virtual_memory()

        ram_used = memory.used / (1024 ** 3)
        ram_total = memory.total / (1024 ** 3)

        ram_percent = memory.percent

        self.ram_card.value_label.setText(
            f"{ram_used:.2f} GB / {ram_total:.2f} GB ({ram_percent:.1f}%)"
        )

        self.ram_card.progress_bar.setValue(
            int(ram_percent)
        )

        # DISK
        disk = psutil.disk_usage("C:\\")

        disk_used = disk.used / (1024 ** 3)
        disk_total = disk.total / (1024 ** 3)

        disk_percent = disk.percent

        self.disk_card.value_label.setText(
            f"{disk_used:.1f} GB / {disk_total:.1f} GB ({disk_percent:.1f}%)"
        )

        self.disk_card.progress_bar.setValue(
            int(disk_percent)
        )

        # SYSTEM INFORMATION
        processor = platform.processor()
        operating_system = platform.system()
        architecture = platform.machine()

        self.system_info.setText(
            f"OPERATING SYSTEM: {operating_system}\n"
            f"PROCESSOR: {processor}\n"
            f"ARCHITECTURE: {architecture}\n"
            f"CPU CORES: {psutil.cpu_count(logical=False)} PHYSICAL / "
            f"{psutil.cpu_count(logical=True)} LOGICAL\n"
            f"BOOT TIME: {psutil.boot_time():.0f} (UNIX TIMESTAMP)"
        )


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SystemMonitor()
    window.show()

    sys.exit(app.exec())