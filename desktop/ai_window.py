import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QLineEdit
)
from PySide6.QtCore import Qt, QThread, Signal
from ai.llm_engine import ask


class AIWorker(QThread):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, message):
        super().__init__()
        self.message = message

    def run(self):
        try:
            response = ask(self.message)
            self.finished.emit(response)
        except Exception as e:
            self.error.emit(str(e))


class FridayWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("F.R.I.D.A.Y. AI | STARK EDITION")
        self.resize(850, 650)

        layout = QVBoxLayout(self)

        title = QLabel("F.R.I.D.A.Y.")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold; color: #00d9ff;"
        )

        subtitle = QLabel("STARK ARTIFICIAL INTELLIGENCE")

        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.append(
            "F.R.I.D.A.Y.: Buenas tardes, Tony. "
            "Estoy a tu disposición."
        )

        controls = QHBoxLayout()

        self.input = QLineEdit()
        self.input.setPlaceholderText("Escribe un mensaje...")
        self.input.returnPressed.connect(self.send_message)

        self.send = QPushButton("SEND")
        self.send.clicked.connect(self.send_message)

        controls.addWidget(self.input)
        controls.addWidget(self.send)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.chat)
        layout.addLayout(controls)

        self.setStyleSheet("""
            QWidget {
                background-color: #080e18;
                color: #e5f5ff;
            }

            QTextEdit {
                background-color: #101c2c;
                color: #e5f5ff;
                border: 1px solid #087b9e;
                border-radius: 10px;
                padding: 12px;
            }

            QLineEdit {
                background-color: #101c2c;
                color: white;
                border: 1px solid #087b9e;
                border-radius: 8px;
                padding: 12px;
            }

            QPushButton {
                background-color: #075477;
                color: white;
                border: 1px solid #00d9ff;
                border-radius: 8px;
                padding: 12px;
            }

            QPushButton:hover {
                background-color: #087b9e;
            }
        """)

    def send_message(self):
        message = self.input.text().strip()

        if not message:
            return

        self.chat.append(f"TONY: {message}")
        self.input.clear()
        self.input.setEnabled(False)
        self.send.setEnabled(False)

        self.chat.append("F.R.I.D.A.Y.: Procesando...")

        self.worker = AIWorker(message)
        self.worker.finished.connect(self.show_response)
        self.worker.error.connect(self.show_error)
        self.worker.start()

    def show_response(self, response):
        cursor = self.chat.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.select(cursor.SelectionType.LineUnderCursor)
        cursor.removeSelectedText()
        self.chat.setTextCursor(cursor)

        self.chat.append(f"F.R.I.D.A.Y.: {response}")

        self.input.setEnabled(True)
        self.send.setEnabled(True)
        self.input.setFocus()

    def show_error(self, error):
        self.chat.append(f"ERROR: {error}")
        self.input.setEnabled(True)
        self.send.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FridayWindow()
    window.show()
    sys.exit(app.exec())