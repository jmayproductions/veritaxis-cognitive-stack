import cv2
import numpy as np
from PyQt5.QtWidgets import QLabel, QFileDialog, QMessageBox
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt

class ImageAnnotation(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setScaledContents(True)
        self.setMouseTracking(True)

        self.image = None
        self.mask = None
        self.watershed_result = None
        self.pen_size = 5
        self.scale = 1.0
        self.alpha = 0.5
        self.drawing = False

    def load_image(self, file_path):
        self.image = cv2.imread(file_path)
        if self.image is None:
            QMessageBox.warning(self, "Error", "Failed to load image.")
            return

        self.mask = np.zeros(self.image.shape[:2], dtype=np.int32)
        self.watershed_result = None
        self.update_display()

    def save_mask(self, file_path):
        if self.mask is not None:
            cv2.imwrite(file_path, self.mask)
            QMessageBox.information(self, "Saved", f"Mask saved to {file_path}.")

    def run_watershed(self):
        if self.image is None or self.mask is None:
            QMessageBox.warning(self, "Error", "No image or mask to process.")
            return

        markers = self.mask.copy()
        cv2.watershed(self.image, markers)
        self.watershed_result = markers
        QMessageBox.information(self, "Watershed", "Watershed algorithm completed.")
        self.update_display()

    def update_display(self):
        if self.image is None:
            return

        overlay = self.image.copy()
        if self.mask is not None:
            overlay[self.mask > 0] = [0, 255, 0]  # Green overlay for mask

        if self.watershed_result is not None:
            overlay[self.watershed_result == -1] = [0, 0, 255]  # Red boundary for watershed

        blended = cv2.addWeighted(self.image, 1 - self.alpha, overlay, self.alpha, 0)
        qimage = QImage(blended.data, blended.shape[1], blended.shape[0], blended.strides[0], QImage.Format_RGB888)
        self.setPixmap(QPixmap.fromImage(qimage))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = True
            self.draw_on_mask(event.pos())

    def mouseMoveEvent(self, event):
        if self.drawing:
            self.draw_on_mask(event.pos())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = False

    def draw_on_mask(self, pos):
        if self.image is None or self.mask is None:
            return

        x = int(pos.x() / self.scale)
        y = int(pos.y() / self.scale)
        cv2.circle(self.mask, (x, y), self.pen_size, 1, -1)
        self.update_display()
