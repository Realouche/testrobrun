from pathlib import Path
import cv2

class VisionEngine:
    """
    Screenshot-based computer-vision pipeline.

    This starter validates and loads a user-selected screenshot. It does not
    claim to recognize Robrun entities yet: reliable recognition requires
    representative screenshots and labeled examples for each entity class.
    """
    def __init__(self):
        self.last_image = None

    def load_screenshot(self, path):
        path = str(Path(path))
        image = cv2.imread(path)
        if image is None:
            raise ValueError("Could not read the selected image.")
        self.last_image = image
        return image

    def detect(self):
        # Intentionally empty until Robrun-specific, permitted visual
        # recognition rules or a trained model are supplied.
        return []
