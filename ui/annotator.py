from datetime import datetime
from pathlib import Path
import shutil

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPen, QPixmap, QPainter
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFileDialog, QGraphicsRectItem,
    QGraphicsScene, QGraphicsView, QHBoxLayout, QLabel, QMessageBox,
    QPushButton, QVBoxLayout
)


class AnnotationView(QGraphicsView):
    """Draw bounding boxes in original screenshot coordinates."""
    def __init__(self, pixmap, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.scene.addPixmap(pixmap)
        self.scene.setSceneRect(QRectF(0, 0, pixmap.width(), pixmap.height()))
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.start_point = None
        self.preview = None
        self.annotations = []
        self.current_class = 0
        self.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            point = self.mapToScene(event.position().toPoint())
            if self.scene.sceneRect().contains(point):
                self.start_point = point
                self.preview = QGraphicsRectItem(QRectF(point, point))
                self.preview.setPen(QPen(QColor(255, 190, 70), 2))
                self.scene.addItem(self.preview)
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.start_point is not None and self.preview is not None:
            point = self.mapToScene(event.position().toPoint())
            point.setX(max(0, min(point.x(), self.scene.sceneRect().width())))
            point.setY(max(0, min(point.y(), self.scene.sceneRect().height())))
            self.preview.setRect(QRectF(self.start_point, point).normalized())
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.start_point is not None and self.preview is not None:
            rect = self.preview.rect().intersected(self.scene.sceneRect())
            self.scene.removeItem(self.preview)
            self.preview = None
            self.start_point = None
            if rect.width() >= 5 and rect.height() >= 5:
                item = QGraphicsRectItem(rect)
                color = QColor(255, 190, 70) if self.current_class == 0 else QColor(255, 110, 130)
                item.setPen(QPen(color, 2))
                self.scene.addItem(item)
                self.annotations.append((self.current_class, rect, item))
            return
        super().mouseReleaseEvent(event)

    def undo(self):
        if self.annotations:
            _, _, item = self.annotations.pop()
            self.scene.removeItem(item)


class AnnotationDialog(QDialog):
    """Label NPCs and vehicles and export a YOLO-format training dataset."""
    def __init__(self, image_path, parent=None):
        super().__init__(parent)
        self.image_path = Path(image_path)
        self.pixmap = QPixmap(str(self.image_path))
        if self.pixmap.isNull():
            raise ValueError("The selected image could not be opened.")

        self.setWindowTitle("Label Robrun screenshot")
        self.resize(1000, 720)
        layout = QVBoxLayout(self)

        help_text = QLabel(
            "Select a class, then drag a rectangle around each visible object. "
            "Use Undo to remove the last box."
        )
        help_text.setWordWrap(True)
        layout.addWidget(help_text)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Object class:"))
        self.class_box = QComboBox()
        self.class_box.addItems(["NPC", "Vehicle"])
        self.class_box.currentIndexChanged.connect(self._class_changed)
        controls.addWidget(self.class_box)
        controls.addStretch()
        undo_button = QPushButton("Undo last box")
        undo_button.clicked.connect(self._undo)
        controls.addWidget(undo_button)
        layout.addLayout(controls)

        self.view = AnnotationView(self.pixmap)
        layout.addWidget(self.view, 1)

        self.count_label = QLabel("Boxes: 0")
        layout.addWidget(self.count_label)

        buttons = QDialogButtonBox()
        save_button = buttons.addButton("Save labels", QDialogButtonBox.ButtonRole.AcceptRole)
        cancel_button = buttons.addButton(QDialogButtonBox.StandardButton.Cancel)
        save_button.clicked.connect(self._save)
        cancel_button.clicked.connect(self.reject)
        layout.addWidget(buttons)

    def _class_changed(self, index):
        self.view.current_class = index

    def _undo(self):
        self.view.undo()
        self.count_label.setText(f"Boxes: {len(self.view.annotations)}")

    def _save(self):
        if not self.view.annotations:
            QMessageBox.information(self, "No labels", "Draw at least one NPC or vehicle box first.")
            return

        root = Path.home() / "Documents" / "RobrunESP" / "dataset"
        images_dir = root / "images" / "train"
        labels_dir = root / "labels" / "train"
        images_dir.mkdir(parents=True, exist_ok=True)
        labels_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        image_name = f"{self.image_path.stem}_{stamp}{self.image_path.suffix.lower()}"
        image_target = images_dir / image_name
        label_target = labels_dir / f"{Path(image_name).stem}.txt"
        shutil.copy2(self.image_path, image_target)

        image_width = self.pixmap.width()
        image_height = self.pixmap.height()
        rows = []
        for class_id, rect, _ in self.view.annotations:
            x_center = (rect.x() + rect.width() / 2) / image_width
            y_center = (rect.y() + rect.height() / 2) / image_height
            width = rect.width() / image_width
            height = rect.height() / image_height
            rows.append(
                f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}"
            )
        label_target.write_text("\n".join(rows) + "\n", encoding="utf-8")

        yaml_path = root / "dataset.yaml"
        yaml_path.write_text(
            "path: .\n"
            "train: images/train\n"
            "val: images/train\n"
            "names:\n"
            "  0: NPC\n"
            "  1: Vehicle\n",
            encoding="utf-8",
        )
        QMessageBox.information(
            self, "Labels saved",
            f"Saved {len(rows)} labels.\n\nDataset folder:\n{root}"
        )
        self.accept()
