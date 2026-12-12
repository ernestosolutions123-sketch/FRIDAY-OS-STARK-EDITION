import sys
import math

from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import (
    QPainter, QColor, QPen, QRadialGradient, QFont
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QFrame
)


class ReactorCore(QWidget):

    def __init__(self):
        super().__init__()

        self.angle = 0
        self.power = True
        self.setMinimumSize(420, 420)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(30)

    def animate(self):
        if self.power:
            self.angle = (self.angle + 2) % 360
            self.update()

    def set_power(self, state):
        self.power = state
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center_x = self.width() / 2
        center_y = self.height() / 2

        radius = min(self.width(), self.height()) * 0.42

        painter.translate(center_x, center_y)

        if self.power:
            glow = QRadialGradient(0, 0, radius)
            glow.setColorAt(0, QColor(0, 220, 255, 70))
            glow.setColorAt(0.5, QColor(0, 120, 180, 35))
            glow.setColorAt(1, QColor(0, 0, 0, 0))

            painter.setBrush(glow)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(
                QRectF(-radius, -radius, radius * 2, radius * 2)
            )

        # ANILLOS EXTERIORES

        for i in range(5):

            r = radius - i * 13

            color = QColor(0, 210, 255)
            color.setAlpha(180 - i * 20)

            pen = QPen(color, 2)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            painter.drawEllipse(
                QRectF(-r, -r, r * 2, r * 2)
            )

        # ANILLOS GIRATORIOS

        painter.save()
        painter.rotate(self.angle)

        for i in range(4):

            r = radius - 25 - i * 18

            pen = QPen(QColor(0, 230, 255), 4)
            painter.setPen(pen)

            painter.drawArc(
                QRectF(-r, -r, r * 2, r * 2),
                0,
                220 * 16
            )

        painter.restore()

        # ANILLO INTERIOR

        painter.setPen(QPen(QColor("#00d9ff"), 5))
        painter.drawEllipse(
            QRectF(-radius * 0.43, -radius * 0.43,
                   radius * 0.86, radius * 0.86)
        )

        # NÚCLEO CENTRAL

        if self.power:

            core = QRadialGradient(0, 0, radius * 0.4)
            core.setColorAt(0, QColor(255, 255, 255))
            core.setColorAt(0.25, QColor(0, 240, 255))
            core.setColorAt(0.7, QColor(0, 120, 200))
            core.setColorAt(1, QColor(0, 30, 70))

            painter.setBrush(core)
            painter.setPen(QPen(QColor("#8fffff"), 2))

            painter.drawEllipse(
                QRectF(
                    -radius * 0.32,
                    -radius * 0.32,
                    radius * 0.64,
                    radius * 0.64
                )
            )

        else:

            painter.setBrush(QColor("#101c27"))
            painter.setPen(QPen(QColor("#344b5a"), 2))

            painter.drawEllipse(
                QRectF(
                    -radius * 0.32,
                    -radius * 0.32,
                    radius * 0.64,
                    radius * 0.64
                )
            )

        painter.end()


class ArcReactorWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK ARC REACTOR MK-I")
        self.resize(950, 750)

        self.power = True
        self.energy = 100.0
        self.temperature = 32.0

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #06111c;
                color: #d9f6ff;
                font-family: Segoe UI;
            }

            QLabel {
                color: #d9f6ff;
            }

            QPushButton {
                background-color: #102638;
                color: #00d9ff;
                border: 1px solid #087fa5;
                border-radius: 7px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #12445c;
            }
        """)

        self.build_interface()

        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_diagnostics)
        self.update_timer.start(1000)

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(30, 20, 30, 20)

        title = QLabel("STARK ARC REACTOR")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 30px;
            font-weight: bold;
            color: #00d9ff;
        """)

        subtitle = QLabel("MK-I  |  ENERGY CORE SIMULATION")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #6baac0;")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        layout.addSpacing(15)

        self.reactor = ReactorCore()

        layout.addWidget(
            self.reactor,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addSpacing(15)

        # DIAGNOSTICS

        diagnostics = QHBoxLayout()

        self.energy_label = self.create_status(
            "ENERGY LEVEL", "100%"
        )

        self.temperature_label = self.create_status(
            "CORE TEMPERATURE", "32 °C"
        )

        self.status_label = self.create_status(
            "REACTOR STATUS", "ONLINE"
        )

        diagnostics.addWidget(self.energy_label)
        diagnostics.addWidget(self.temperature_label)
        diagnostics.addWidget(self.status_label)

        layout.addLayout(diagnostics)

        # CONTROLS

        controls = QHBoxLayout()

        self.power_button = QPushButton("SHUT DOWN CORE")
        self.power_button.clicked.connect(self.toggle_power)

        diagnostic_button = QPushButton("RUN DIAGNOSTICS")
        diagnostic_button.clicked.connect(self.run_diagnostics)

        controls.addWidget(self.power_button)
        controls.addWidget(diagnostic_button)

        layout.addLayout(controls)

        footer = QLabel(
            "STARK INDUSTRIES  |  EXPERIMENTAL MK-I"
        )

        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #426d80;")

        layout.addStretch()
        layout.addWidget(footer)

    def create_status(self, title, value):

        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #0b2030;
                border: 1px solid #087fa5;
                border-radius: 8px;
                padding: 10px;
            }
        """)

        box = QVBoxLayout(frame)

        heading = QLabel(title)
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet(
            "font-size: 11px; color: #70b8cc;"
        )

        value_label = QLabel(value)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("""
            font-size: 21px;
            font-weight: bold;
            color: #00d9ff;
        """)

        box.addWidget(heading)
        box.addWidget(value_label)

        frame.value_label = value_label

        return frame

    def toggle_power(self):

        self.power = not self.power

        self.reactor.set_power(self.power)

        if self.power:

            self.power_button.setText("SHUT DOWN CORE")
            self.status_label.value_label.setText("ONLINE")

        else:

            self.power_button.setText("ACTIVATE CORE")
            self.status_label.value_label.setText("OFFLINE")

    def update_diagnostics(self):

        if self.power:

            self.energy = 100.0
            self.temperature = 32 + 2 * math.sin(
                self.update_timer.remainingTime() / 1000
            )

        else:

            self.temperature = max(
                20, self.temperature - 0.5
            )

        self.energy_label.value_label.setText(
            f"{self.energy:.1f}%"
        )

        self.temperature_label.value_label.setText(
            f"{self.temperature:.1f} °C"
        )

        if not self.power:
            self.status_label.value_label.setText("OFFLINE")

    def run_diagnostics(self):

        if self.power:
            self.status_label.value_label.setText("NOMINAL")
        else:
            self.status_label.value_label.setText("OFFLINE")


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = ArcReactorWindow()
    window.show()

    sys.exit(app.exec())