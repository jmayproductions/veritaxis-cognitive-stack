
from PIL import Image
import numpy as np

def check_drift(new_frame_path, anchor_frame_path):
    img1 = np.array(Image.open(new_frame_path).convert('RGB'))
    img2 = np.array(Image.open(anchor_frame_path).convert('RGB'))

    diff = np.abs(img1.astype('int16') - img2.astype('int16'))
    pixel_diff = np.count_nonzero(np.any(diff > 20, axis=-1))
    total_pixels = img1.shape[0] * img1.shape[1]

    pixel_diff_pct = (pixel_diff / total_pixels) * 100
    rgb_l2 = np.linalg.norm(diff)

    return {
        "pixel_diff_percentage": pixel_diff_pct,
        "rgb_l2_norm": rgb_l2
    }
