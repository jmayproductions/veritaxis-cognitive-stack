from PyQt5.QtGui import QPainter, QColor, QPen
from PyQt5.QtCore import QRectF

class SpriteBox:
    def __init__(self, x, y, width, height):
        self.bounding_rectangle = QRectF(x, y, width, height)
        self.is_selected = False

    @property
    def position(self):
        return self.bounding_rectangle.topLeft()

    @position.setter
    def position(self, value):
        self.bounding_rectangle.moveTo(value)

    def draw(self, painter: QPainter):
        pen = QPen(QColor("white"), 1)
        if self.is_selected:
            pen.setColor(QColor("cornflowerblue"))
        painter.setPen(pen)
        painter.drawRect(self.bounding_rectangle)

        if self.is_selected:
            top = self.bounding_rectangle.top()
            left = self.bounding_rectangle.left()
            bottom = self.bounding_rectangle.bottom()
            right = self.bounding_rectangle.right()

            handle_pen = QPen(QColor("cornflowerblue"), 2)
            painter.setPen(handle_pen)
            painter.drawRect(QRectF(left - 1, top - 1, 2, 2))
            painter.drawRect(QRectF(right - 1, top - 1, 2, 2))
            painter.drawRect(QRectF(left - 1, bottom - 1, 2, 2))
            painter.drawRect(QRectF(right - 1, bottom - 1, 2, 2))
