import sys
import os
import subprocess
import platform

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QLineEdit
)


class CommandWorker(QThread):

    finished_command = Signal(str)

    def __init__(self, command, working_directory):
        super().__init__()
        self.command = command
        self.working_directory = working_directory

    def run(self):

        try:
            if platform.system() == "Windows":

                result = subprocess.run(
                    ["powershell.exe", "-NoProfile", "-Command",
                     self.command],
                    cwd=self.working_directory,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60
                )

            else:

                result = subprocess.run(
                    self.command,
                    cwd=self.working_directory,
                    shell=True,
                    executable="/bin/bash",
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60
                )

            output = result.stdout

            if result.stderr:
                output += "\n" + result.stderr

            if not output.strip():
                output = f"Command completed. Exit code: {result.returncode}"

            self.finished_command.emit(output)

        except subprocess.TimeoutExpired:
            self.finished_command.emit(
                "ERROR: Command execution timed out."
            )

        except Exception as error:
            self.finished_command.emit(
                f"TERMINAL ERROR: {error}"
            )


class StarkTerminal(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK TERMINAL")
        self.resize(1000, 700)

        self.working_directory = os.getcwd()
        self.worker = None

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #06111c;
                color: #d9f6ff;
                font-family: Consolas;
            }

            QPushButton {
                background-color: #102638;
                color: #00d9ff;
                border: 1px solid #087fa5;
                border-radius: 6px;
                padding: 9px;
            }

            QPushButton:hover {
                background-color: #12445c;
            }

            QTextEdit, QLineEdit {
                background-color: #030b12;
                color: #00e5ff;
                border: 1px solid #087fa5;
                border-radius: 5px;
                padding: 9px;
                font-family: Consolas;
                font-size: 13px;
            }
        """)

        self.build_interface()

        self.print_line(
            "STARK TERMINAL — VERSION 1.0"
        )

        self.print_line(
            "STARK INDUSTRIES COMMAND INTERFACE"
        )

        self.print_line(
            f"OPERATING SYSTEM: {platform.system()}"
        )

        self.print_line(
            f"WORKING DIRECTORY: {self.working_directory}"
        )

        self.print_line(
            "Type a command and press ENTER."
        )

        self.print_line("")

    def build_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("STARK TERMINAL")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title.setStyleSheet("""
            font-size: 27px;
            font-weight: bold;
            color: #00d9ff;
        """)

        subtitle = QLabel(
            "SYSTEM COMMAND INTERFACE"
        )

        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title)
        layout.addWidget(subtitle)

        toolbar = QHBoxLayout()

        clear_button = QPushButton("CLEAR")
        clear_button.clicked.connect(self.clear_terminal)

        home_button = QPushButton("HOME")
        home_button.clicked.connect(self.go_home)

        refresh_button = QPushButton("REFRESH")
        refresh_button.clicked.connect(self.show_directory)

        toolbar.addWidget(clear_button)
        toolbar.addWidget(home_button)
        toolbar.addWidget(refresh_button)
        toolbar.addStretch()

        layout.addLayout(toolbar)

        self.output = QTextEdit()
        self.output.setReadOnly(True)

        layout.addWidget(self.output)

        self.directory_label = QLabel(
            self.working_directory
        )

        self.directory_label.setStyleSheet(
            "color: #6baac0;"
        )

        layout.addWidget(self.directory_label)

        input_layout = QHBoxLayout()

        self.prompt = QLabel("STARK >")
        self.prompt.setStyleSheet(
            "color: #00d9ff; font-weight: bold;"
        )

        self.command_input = QLineEdit()
        self.command_input.setPlaceholderText(
            "Enter system command..."
        )

        self.command_input.returnPressed.connect(
            self.execute_command
        )

        input_layout.addWidget(self.prompt)
        input_layout.addWidget(self.command_input)

        layout.addLayout(input_layout)

    def print_line(self, text):

        self.output.append(text)

        cursor = self.output.textCursor()
        cursor.movePosition(
            QTextCursor.MoveOperation.End
        )

        self.output.setTextCursor(cursor)

    def execute_command(self):

        command = self.command_input.text().strip()

        if not command:
            return

        if self.worker is not None and self.worker.isRunning():
            self.print_line("A command is already running.")
            return

        self.command_input.clear()

        self.print_line(
            f"\nSTARK > {command}"
        )

        # CHANGE DIRECTORY

        if command.lower().startswith("cd "):

            path = command[3:].strip().strip('"')

            if not os.path.isabs(path):
                path = os.path.join(
                    self.working_directory,
                    path
                )

            if os.path.isdir(path):

                self.working_directory = os.path.abspath(path)

                self.directory_label.setText(
                    self.working_directory
                )

                self.print_line(
                    f"Directory changed: {self.working_directory}"
                )

            else:

                self.print_line("ERROR: Directory not found.")

            return

        # EXECUTE COMMAND

        self.worker = CommandWorker(
            command,
            self.working_directory
        )

        self.worker.finished_command.connect(
            self.command_finished
        )

        self.command_input.setEnabled(False)

        self.worker.start()

    def command_finished(self, result):

        self.print_line(result)

        self.command_input.setEnabled(True)
        self.command_input.setFocus()

    def clear_terminal(self):

        self.output.clear()

    def go_home(self):

        if platform.system() == "Windows":
            self.working_directory = os.path.expanduser("~")
        else:
            self.working_directory = os.path.expanduser("~")

        self.directory_label.setText(
            self.working_directory
        )

        self.print_line(
            f"Directory changed: {self.working_directory}"
        )

    def show_directory(self):

        self.print_line(
            f"CURRENT DIRECTORY: {self.working_directory}"
        )


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = StarkTerminal()
    window.show()

    sys.exit(app.exec())