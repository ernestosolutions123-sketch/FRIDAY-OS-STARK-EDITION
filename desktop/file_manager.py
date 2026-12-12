import sys
import os
import shutil

from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QTreeView, QFileSystemModel,
    QMessageBox, QInputDialog
)
from PySide6.QtCore import QDir
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl


class StarkFileManager(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK FILE MANAGER")
        self.resize(1150, 750)

        self.clipboard_path = None

        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)

        title = QLabel("STARK FILE MANAGER")
        title.setStyleSheet(
            "font-size: 27px; font-weight: bold; color: #00d9ff;"
        )

        root.addWidget(title)

        # NAVIGATION
        navigation = QHBoxLayout()

        self.path_bar = QLineEdit(str(Path.home()))
        self.path_bar.returnPressed.connect(self.navigate)

        back = QPushButton("HOME")
        back.clicked.connect(self.go_home)

        up = QPushButton("UP")
        up.clicked.connect(self.go_up)

        refresh = QPushButton("REFRESH")
        refresh.clicked.connect(self.refresh)

        navigation.addWidget(back)
        navigation.addWidget(up)
        navigation.addWidget(self.path_bar)
        navigation.addWidget(refresh)

        root.addLayout(navigation)

        # SEARCH
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar archivos por nombre...")
        self.search.textChanged.connect(self.filter_files)

        root.addWidget(self.search)

        # FILE SYSTEM
        self.model = QFileSystemModel()
        self.model.setRootPath(QDir.rootPath())
        self.model.setFilter(
            QDir.AllEntries | QDir.NoDotAndDotDot
        )

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(
            self.model.index(str(Path.home()))
        )

        self.tree.setColumnWidth(0, 350)
        self.tree.doubleClicked.connect(self.open_item)

        root.addWidget(self.tree)

        # ACTIONS
        actions = QHBoxLayout()

        new_folder = QPushButton("NEW FOLDER")
        new_folder.clicked.connect(self.create_folder)

        copy = QPushButton("COPY")
        copy.clicked.connect(self.copy_item)

        paste = QPushButton("PASTE")
        paste.clicked.connect(self.paste_item)

        delete = QPushButton("DELETE")
        delete.clicked.connect(self.delete_item)

        actions.addWidget(new_folder)
        actions.addWidget(copy)
        actions.addWidget(paste)
        actions.addWidget(delete)

        root.addLayout(actions)

        # THEME
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #080e18;
                color: #e5f5ff;
            }

            QLabel {
                color: #00d9ff;
                border: none;
            }

            QTreeView {
                background-color: #101c2c;
                color: #e5f5ff;
                border: 1px solid #087b9e;
                selection-background-color: #075477;
            }

            QLineEdit {
                background-color: #101c2c;
                color: white;
                border: 1px solid #087b9e;
                border-radius: 7px;
                padding: 10px;
            }

            QPushButton {
                background-color: #122b40;
                color: #00d9ff;
                border: 1px solid #087b9e;
                border-radius: 8px;
                padding: 11px;
            }

            QPushButton:hover {
                background-color: #075477;
            }
        """)

    def navigate(self):
        path = self.path_bar.text().strip()

        if os.path.isdir(path):
            self.tree.setRootIndex(self.model.index(path))
            self.search.clear()
        else:
            QMessageBox.warning(
                self, "STARK", "La carpeta no existe."
            )

    def go_home(self):
        path = str(Path.home())
        self.path_bar.setText(path)
        self.tree.setRootIndex(self.model.index(path))

    def go_up(self):
        current = Path(self.path_bar.text())
        parent = current.parent

        self.path_bar.setText(str(parent))
        self.tree.setRootIndex(self.model.index(str(parent)))

    def refresh(self):
        self.tree.viewport().update()

    def open_item(self, index):
        path = self.model.filePath(index)

        if os.path.isdir(path):
            self.path_bar.setText(path)
            self.tree.setRootIndex(self.model.index(path))
            self.search.clear()
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def selected_path(self):
        index = self.tree.currentIndex()

        if not index.isValid():
            return None

        return self.model.filePath(index)

    def create_folder(self):
        name, ok = QInputDialog.getText(
            self, "STARK FILE MANAGER", "Nombre de la carpeta:"
        )

        if ok and name.strip():
            destination = Path(self.path_bar.text()) / name.strip()

            try:
                destination.mkdir()
                self.refresh()
            except OSError as error:
                QMessageBox.warning(self, "Error", str(error))

    def copy_item(self):
        path = self.selected_path()

        if path:
            self.clipboard_path = path

    def paste_item(self):
        if not self.clipboard_path:
            return

        source = Path(self.clipboard_path)
        destination = Path(self.path_bar.text()) / source.name

        if destination.exists():
            QMessageBox.warning(
                self, "STARK", "Ya existe un elemento con ese nombre."
            )
            return

        try:
            if source.is_dir():
                shutil.copytree(source, destination)
            else:
                shutil.copy2(source, destination)

            self.refresh()

        except OSError as error:
            QMessageBox.warning(self, "Error", str(error))

    def delete_item(self):
        path = self.selected_path()

        if not path:
            return

        confirm = QMessageBox.question(
            self,
            "STARK FILE MANAGER",
            f"¿Eliminar este elemento?\n\n{path}",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm != QMessageBox.Yes:
            return

        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)

            self.refresh()

        except OSError as error:
            QMessageBox.warning(self, "Error", str(error))

    def filter_files(self, text):
        if text.strip():
            self.model.setNameFilters([f"*{text}*"])
            self.model.setNameFilterDisables(False)
        else:
            self.model.setNameFilters([])


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = StarkFileManager()
    window.show()

    sys.exit(app.exec())