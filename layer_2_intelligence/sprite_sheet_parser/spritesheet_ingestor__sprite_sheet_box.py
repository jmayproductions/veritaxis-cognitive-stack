from PyQt5.QtGui import QPainter, QPixmap
from PyQt5.QtCore import QRectF
from .sprite_box import SpriteBox

class SpriteSheetBox:
    def __init__(self, texture_path):
        self.texture = QPixmap(texture_path)
        self.origin = self.texture.rect().center()
        self.bounding_rectangle = QRectF(
            -self.texture.width() / 2,
            -self.texture.height() / 2,
            self.texture.width(),
            self.texture.height()
        )
        self.sprite_boxes = []

    def draw(self, painter: QPainter):
        painter.drawPixmap(self.bounding_rectangle.topLeft(), self.texture)

        for sprite_box in self.sprite_boxes:
            sprite_box.draw(painter)

    def add_sprite_box(self, x, y, width, height):
        sprite_box = SpriteBox(x, y, width, height)
        self.sprite_boxes.append(sprite_box)

    def dispose(self):
        self.texture = None
