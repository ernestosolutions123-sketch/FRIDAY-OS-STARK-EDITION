import sys

from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLineEdit, QFrame, QListWidget, QScrollArea
)
from PySide6.QtCore import Qt


class StarkStore(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("STARK STORE | STARK EDITION")
        self.resize(1150, 750)

        self.apps = [
            ("Firefox", "Internet", "Navegador web"),
            ("VLC Media Player", "Multimedia", "Reproductor multimedia"),
            ("GIMP", "Diseño", "Editor de imágenes"),
            ("LibreOffice", "Productividad", "Suite ofimática"),
            ("Visual Studio Code", "Desarrollo", "Editor de código"),
            ("Blender", "Diseño", "Modelado y animación 3D"),
            ("OBS Studio", "Multimedia", "Grabación y streaming"),
            ("Thunderbird", "Productividad", "Cliente de correo"),
            ("Audacity", "Multimedia", "Editor de audio"),
            ("Krita", "Diseño", "Pintura digital"),
            ("Python", "Desarrollo", "Entorno de programación"),
            ("Kdenlive", "Multimedia", "Editor de vídeo")
        ]

        self.current_category = "Todas"

        root = QVBoxLayout(self)

        # HEADER
        header = QHBoxLayout()

        logo = QLabel("STARK STORE")
        logo.setStyleSheet(
            "font-size: 30px; font-weight: bold; color: #00d9ff;"
        )

        version = QLabel("APPLICATION CENTER 1.0")

        header.addWidget(logo)
        header.addStretch()
        header.addWidget(version)

        root.addLayout(header)

        # SEARCH
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar aplicaciones...")
        self.search.textChanged.connect(self.refresh_apps)

        root.addWidget(self.search)

        # BODY
        body = QHBoxLayout()

        sidebar = QFrame()
        sidebar.setFixedWidth(210)

        side = QVBoxLayout(sidebar)

        side.addWidget(QLabel("CATEGORÍAS"))

        categories = [
            "Todas",
            "Internet",
            "Productividad",
            "Multimedia",
            "Diseño",
            "Desarrollo"
        ]

        for category in categories:
            button = QPushButton(category)
            button.clicked.connect(
                lambda checked=False, c=category:
                self.select_category(c)
            )
            side.addWidget(button)

        side.addStretch()

        self.library = QLabel("12 aplicaciones disponibles")
        side.addWidget(self.library)

        # APPLICATION CATALOG
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)

        self.catalog = QWidget()
        self.grid = QGridLayout(self.catalog)

        self.scroll.setWidget(self.catalog)

        body.addWidget(sidebar)
        body.addWidget(self.scroll)

        root.addLayout(body)

        # STYLE
        self.setStyleSheet("""
            QWidget {
                background-color: #080e18;
                color: #e5f5ff;
            }

            QFrame {
                background-color: #101c2c;
                border: 1px solid #126080;
                border-radius: 10px;
            }

            QLabel {
                color: #00d9ff;
                border: none;
            }

            QPushButton {
                background-color: #122b40;
                color: #00d9ff;
                border: 1px solid #087b9e;
                border-radius: 8px;
                padding: 12px;
            }

            QPushButton:hover {
                background-color: #075477;
            }

            QLineEdit {
                background-color: #101c2c;
                color: white;
                border: 1px solid #087b9e;
                border-radius: 8px;
                padding: 12px;
            }

            QScrollArea {
                border: none;
            }
        """)

        self.refresh_apps()

    def select_category(self, category):
        self.current_category = category
        self.refresh_apps()

    def refresh_apps(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        query = self.search.text().lower()
        visible = 0

        for name, category, description in self.apps:

            if self.current_category != "Todas":
                if category != self.current_category:
                    continue

            if query not in name.lower():
                continue

            card = QFrame()
            card.setMinimumSize(250, 155)

            layout = QVBoxLayout(card)

            title = QLabel(name)
            title.setStyleSheet(
                "font-size: 18px; font-weight: bold;"
            )

            category_label = QLabel(category)
            description_label = QLabel(description)

            details = QPushButton("VER DETALLES")
            details.clicked.connect(
                lambda checked=False, n=name, d=description:
                self.show_details(n, d)
            )

            layout.addWidget(title)
            layout.addWidget(category_label)
            layout.addWidget(description_label)
            layout.addStretch()
            layout.addWidget(details)

            self.grid.addWidget(
                card,
                visible // 3,
                visible % 3
            )

            visible += 1

        self.library.setText(
            f"{visible} aplicaciones encontradas"
        )

    def show_details(self, name, description):
        from PySide6.QtWidgets import QMessageBox

        QMessageBox.information(
            self,
            name,
            f"{name}\n\n{description}\n\n"
            "Aplicación del catálogo STARK STORE.\n"
            "La instalación se habilitará mediante "
            "los repositorios oficiales de Ubuntu."
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StarkStore()
    window.show()
    sys.exit(app.exec())