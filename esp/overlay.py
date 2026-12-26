from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor, QPainter, QPen, QFont
from PySide6.QtWidgets import QWidget
from config import DEFAULT_CATEGORIES

CATEGORY_COLORS = {
    "Players": QColor(70, 170, 255),
    "NPCs": QColor(255, 190, 70),
    "Loot": QColor(100, 220, 130),
    "Resources": QColor(190, 130, 255),
    "Vehicles": QColor(255, 110, 130),
}

class Overlay(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Robrun ESP Overlay")
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setGeometry(100, 100, 900, 600)
        self.entities = []
        self.visible_categories = DEFAULT_CATEGORIES.copy()
        self.demo_mode = False

    def set_entities(self, entities):
        self.entities = list(entities)
        self.update()

    def set_category_visible(self, category, visible):
        self.visible_categories[category] = visible
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        for entity in self.entities:
            if not self.visible_categories.get(entity.category, False):
                continue
            color = CATEGORY_COLORS.get(entity.category, QColor("white"))
            pen = QPen(color, 2)
            painter.setPen(pen)
            rect = QRect(entity.x, entity.y, entity.width, entity.height)
            painter.drawRect(rect)
            painter.fillRect(
                QRect(entity.x, max(0, entity.y - 23), max(90, len(entity.label) * 8), 21),
                QColor(15, 18, 24, 205)
            )
            painter.setPen(QColor("white"))
            painter.drawText(entity.x + 5, max(15, entity.y - 8), entity.label)
