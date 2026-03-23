
import numpy as np, cv2
from PIL import Image
from typing import Tuple, List

def to_numpy_rgba(img: Image.Image) -> np.ndarray:
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    return np.array(img)

def nearest_resize(img: Image.Image, scale: float) -> Image.Image:
    if scale == 1.0:
        return img
    w, h = img.size
    return img.resize((int(w*scale), int(h*scale)), resample=Image.NEAREST)

def extract_palette(imgs: List[Image.Image], max_colors: int = 256) -> np.ndarray:
    merged = Image.new("RGBA", imgs[0].size)
    step = max(1, len(imgs)//8)
    for i in range(0, len(imgs), step):
        merged = Image.alpha_composite(merged, imgs[i].convert("RGBA"))
    pal_img = merged.convert("P", palette=Image.ADAPTIVE, colors=max_colors)
    palette = pal_img.getpalette()[:max_colors*3]
    colors = []
    for i in range(0, len(palette), 3):
        r,g,b = palette[i:i+3]
        colors.append([r,g,b,255])
    import numpy as np
    return np.array(colors, dtype=np.uint16)

def binarize_alpha_mask(rgba: np.ndarray, thresh: int = 128) -> np.ndarray:
    alpha = rgba[...,3]
    mask = (alpha >= thresh).astype(np.uint8) * 255
    k = np.ones((3,3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=1)
    return mask

def canny_edges(rgba: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(rgba[...,:3], cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, threshold1=40, threshold2=120, L2gradient=True)
    return edges

def farneback_flow(prev_rgba: np.ndarray, next_rgba: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    prev = cv2.cvtColor(prev_rgba[...,:3], cv2.COLOR_RGB2GRAY)
    nxt  = cv2.cvtColor(next_rgba[...,:3], cv2.COLOR_RGB2GRAY)
    flow = cv2.calcOpticalFlowFarneback(prev, nxt, None,
                                        pyr_scale=0.5, levels=3, winsize=15,
                                        iterations=3, poly_n=5, poly_sigma=1.2, flags=0)
    mag, ang = cv2.cartToPolar(flow[...,0], flow[...,1])
    return flow, mag

def pack_spritesheet(frames: List[Image.Image], cols: int, rows: int, bg=(0,0,0,0)) -> Image.Image:
    assert cols*rows >= len(frames), "Grid too small for frames"
    w,h = frames[0].size
    sheet = Image.new("RGBA", (cols*w, rows*h), bg)
    i = 0
    for r in range(rows):
        for c in range(cols):
            if i < len(frames):
                sheet.paste(frames[i], (c*w, r*h))
                i += 1
    return sheet
