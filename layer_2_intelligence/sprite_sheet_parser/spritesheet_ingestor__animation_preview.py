import cv2
import os
import numpy as np
from typing import List

def preview_animation(frames: List[np.ndarray], frame_rate: int = 30):
    """Preview animation using OpenCV."""
    if not frames:
        print("No frames to preview.")
        return

    # Create a window to display the animation
    cv2.namedWindow("Animation Preview", cv2.WINDOW_NORMAL)

    while True:
        for frame in frames:
            cv2.imshow("Animation Preview", frame)
            if cv2.waitKey(int(1000 / frame_rate)) & 0xFF == ord('q'):
                cv2.destroyAllWindows()
                return

# Example usage
if __name__ == "__main__":
    # Load example frames from a directory
    frame_dir = "path/to/frames"
    frames = [cv2.imread(os.path.join(frame_dir, f)) for f in sorted(os.listdir(frame_dir)) if f.endswith('.png')]

    # Preview the animation
    preview_animation(frames, frame_rate=30)
