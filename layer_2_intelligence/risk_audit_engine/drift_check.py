# Drift Detector Script
import cv2
import numpy as np
from pathlib import Path

def detect_drift(frame1_path, frameN_path, threshold=10):
    img1 = cv2.imread(str(frame1_path))
    img2 = cv2.imread(str(frameN_path))
    diff = cv2.absdiff(img1, img2)
    non_zero = np.count_nonzero(diff)
    if non_zero > threshold:
        print(f"⚠️ Drift detected: {non_zero} pixels changed")
    else:
        print("✅ No significant drift detected")

if __name__ == "__main__":
    detect_drift('examples/frame01.png', 'examples/frame12.png')
