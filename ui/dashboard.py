from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QFileDialog, QGroupBox, QMessageBox
)
from config import APP_NAME, DEFAULT_CATEGORIES
from core.entity_manager import EntityManager
from core.vision_engine import VisionEngine
from core.data_provider import AuthorizedGameDataProvider
from core.entities import Entity
from esp.overlay import Overlay

class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(520, 480)
        self.manager = EntityManager()
        self.vision = VisionEngine()
        self.data_provider = AuthorizedGameDataProvider()
        self.overlay = Overlay()
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)

        heading = QLabel("Robrun ESP")
        heading.setStyleSheet("font-size: 24px; font-weight: 700;")
        subtitle = QLabel("Computer vision + authorized game-data adapter")
        subtitle.setStyleSheet("color: #8b929e;")
        layout.addWidget(heading)
        layout.addWidget(subtitle)

        group = QGroupBox("Overlay categories")
        categories_layout = QVBoxLayout(group)
        self.category_checks = {}
        for category, enabled in DEFAULT_CATEGORIES.items():
            check = QCheckBox(category)
            check.setChecked(enabled)
            check.stateChanged.connect(
                lambda state, name=category:
                    self.overlay.set_category_visible(name, state == Qt.CheckState.Checked.value)
            )
            self.category_checks[category] = check
            categories_layout.addWidget(check)
        layout.addWidget(group)

        buttons = QHBoxLayout()
        show_overlay = QPushButton("Show overlay")
        show_overlay.clicked.connect(self.show_overlay)
        hide_overlay = QPushButton("Hide overlay")
        hide_overlay.clicked.connect(self.overlay.hide)
        buttons.addWidget(show_overlay)
        buttons.addWidget(hide_overlay)
        layout.addLayout(buttons)

        load_button = QPushButton("Load screenshot…")
        load_button.clicked.connect(self.load_screenshot)
        layout.addWidget(load_button)

        demo_button = QPushButton("Show demo markers")
        demo_button.clicked.connect(self.show_demo)
        layout.addWidget(demo_button)

        clear_button = QPushButton("Clear markers")
        clear_button.clicked.connect(lambda: self.overlay.set_entities([]))
        layout.addWidget(clear_button)

        self.status = QLabel("Status: ready · No game data source connected")
        self.status.setWordWrap(True)
        self.status.setStyleSheet("color: #8b929e; padding-top: 8px;")
        layout.addWidget(self.status)

        note = QLabel(
            "The screenshot pipeline is ready for Robrun-specific visual models. "
            "The game-data adapter requires an official or explicitly permitted source."
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: #aab2bf;")
        layout.addWidget(note)
        layout.addStretch()
        self.setCentralWidget(central)

    def show_overlay(self):
        self.overlay.show()
        self.overlay.raise_()
        self.status.setText("Status: overlay visible")

    def load_screenshot(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose a Robrun screenshot", "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return
        try:
            self.vision.load_screenshot(path)
            detections = self.vision.detect()
            self.manager.replace(detections)
            self.overlay.set_entities(detections)
            self.status.setText(
                "Screenshot loaded successfully. No Robrun-specific detections "
                "are configured yet; the image-recognition model is the next step."
            )
        except Exception as exc:
            QMessageBox.warning(self, "Screenshot error", str(exc))

    def show_demo(self):
        demo = [
            Entity("Players", "Demo player", 120, 110, 110, 55),
            Entity("NPCs", "Demo NPC", 300, 190, 90, 48),
            Entity("Loot", "Demo loot", 480, 120, 75, 42),
            Entity("Resources", "Demo resource", 200, 340, 100, 45),
            Entity("Vehicles", "Demo vehicle", 520, 350, 130, 65),
        ]
        self.manager.replace(demo)
        self.overlay.set_entities(demo)
        self.overlay.show()
        self.status.setText("Status: demo markers displayed (not real game detections)")

    def closeEvent(self, event):
        self.overlay.close()
        event.accept()
