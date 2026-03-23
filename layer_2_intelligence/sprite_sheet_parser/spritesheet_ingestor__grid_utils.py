from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen
from PyQt5.QtCore import Qt
from PIL import Image

def generate_grid_overlay(grid_size):
    """Generate a grid overlay for the sprite sheet."""
    pixmap = QPixmap(800, 600)  # Example dimensions
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    pen = QPen(QColor(0, 255, 0, 128))  # Semi-transparent green
    pen.setWidth(1)
    painter.setPen(pen)

    for x in range(0, pixmap.width(), grid_size):
        painter.drawLine(x, 0, x, pixmap.height())
    for y in range(0, pixmap.height(), grid_size):
        painter.drawLine(0, y, pixmap.width(), y)

    painter.end()
    return pixmap

def align_grid_smartly(frames):
    """Automatically align the grid based on sprite positions."""
    # Placeholder logic: Adjust grid size based on the first frame's dimensions
    if frames:
        first_frame = frames[0]
        return first_frame.width // 10  # Example: Divide width by 10
    return 10

def generate_custom_grid(frames):
    """Generate a custom grid based on sprite dimensions."""
    if frames:
        first_frame = frames[0]
        return first_frame.width // 5  # Example: Divide width by 5
    return 20

def generate_scaled_preview(frames, resolution_scale):
    """Generate a scaled preview of the animation frames."""
    if not frames:
        raise ValueError("No frames available for preview.")

    first_frame = frames[0]
    scaled_width = int(first_frame.width * resolution_scale)
    scaled_height = int(first_frame.height * resolution_scale)

    scaled_frames = [
        frame.resize((scaled_width, scaled_height), Image.ANTIALIAS) for frame in frames
    ]

    # Convert the first frame to QPixmap directly
    first_frame_qimage = scaled_frames[0].toqimage()
    return QPixmap.fromImage(first_frame_qimage)
