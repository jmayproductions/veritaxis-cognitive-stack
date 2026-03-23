import argparse, os, json, hashlib, imageio.v2 as imageio
from PIL import Image, ImageSequence
import numpy as np, cv2, imagehash
from pathlib import Path
from typing import List, Tuple

from PixelGIFIngestor_Local_Package.utils.pixel_ops import to_numpy_rgba, nearest_resize, extract_palette, binarize_alpha_mask, canny_edges, farneback_flow, pack_spritesheet

def ensure_dir(p): os.makedirs(p, exist_ok=True)
def save_png(img: Image.Image, path: str): img.save(path, optimize=False)

def compose_gif_frames(path: str, bg=(0,0,0,0)) -> Tuple[List[Image.Image], List[int], float]:
    try:
        im = Image.open(path)
    except Exception:
        print("[DEBUG] Attempting to read frames using imageio.get_reader...")
        try:
            rdr = imageio.get_reader(path)
            fps = rdr.get_meta_data().get("fps", 12)
            frames = [Image.fromarray(f).convert("RGBA") for f in rdr]
        except Exception as e:
            print(f"[ERROR] imageio.get_reader failed: {e}. Falling back to Pillow.")
            im = Image.open(path)
            frames = [frame.copy() for frame in ImageSequence.Iterator(im)]
            fps = im.info.get("duration", 100) / 10.0
        delays = [int(1000/fps)] * len(frames)
        return frames, delays, fps

    frames = []
    delays = []
    canvas = Image.new("RGBA", im.size, bg)
    prev = None
    for f in ImageSequence.Iterator(im):
        f_rgba = f.convert("RGBA")
        disposal = f.info.get("disposal", None)
        delay = int(f.info.get("duration", 0))
        canvas.alpha_composite(f_rgba, dest=(0,0))
        frames.append(canvas.copy())
        delays.append(delay if delay>0 else 0)
        if disposal == 2:  # background
            canvas = Image.new("RGBA", im.size, bg)
        elif disposal == 3 and prev is not None:  # previous
            canvas = prev.copy()
        else:
            prev = canvas.copy()
    mean = (sum([d for d in delays if d>0]) / max(1, len([d for d in delays if d>0]))) if any(delays) else 83.3
    fps = 1000.0 / (mean if mean>0 else 83.3)
    return frames, delays, fps

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gif", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--tile", nargs=2, type=int, metavar=("COLS","ROWS"), default=[8,8])
    ap.add_argument("--bg-color", type=str, default="0,0,0,0")
    ap.add_argument("--trim-transparent", action="store_true")
    ap.add_argument("--depth", choices=["off","on"], default="off")
    ap.add_argument("--skip-invalid", action="store_true")
    ap.add_argument("--max-size", type=int, default=4096)
    ap.add_argument("--alpha-thresh", type=int, default=128)
    ap.add_argument("--dedupe-threshold", type=float, default=0.99)
    ap.add_argument("--min-mse", type=float, default=0.0, help="Minimum per-pixel MSE to keep (after pHash)")
    ap.add_argument("--palette-limit", type=int, default=0, help="Quantize to <=N colors if >0")
    ap.add_argument("--flow-save", choices=["npz","off"], default="npz")
    ap.add_argument("--labels", type=str, default="")
    ap.add_argument("--split", type=str, default="")
    ap.add_argument("--source-url", type=str, default="")
    ap.add_argument("--source-license", type=str, default="")
    ap.add_argument("--source-author", type=str, default="")
    args = ap.parse_args()

    gif_path = Path(args.gif)
    out_root = Path(args.out) / args.name
    frames_dir = out_root / "frames"; masks_dir = out_root / "masks"; edges_dir = out_root / "edges"; flow_dir = out_root / "flow"; pal_dir = out_root / "palette"; depth_dir = out_root / "depth"
    for d in [frames_dir, masks_dir, edges_dir, flow_dir, pal_dir]: d.mkdir(parents=True, exist_ok=True)

    bg = tuple(int(x) for x in args.bg_color.split(","))

    try:
        frames, delays, fps = compose_gif_frames(str(gif_path), bg=bg)
    except Exception as e:
        if args.skip_invalid:
            print(f"[SKIP] {gif_path} error: {e}")
            return
        else:
            raise

    # Palette pre-quant (optional)
    if args.palette_limit and args.palette_limit > 0:
        q_frames = []
        for f in frames:
            q = f.convert("P", palette=Image.ADAPTIVE, colors=args.palette_limit).convert("RGBA")
            q_frames.append(q)
        frames = q_frames

    # Max-size guard + scale/trim
    new_frames = []
    for f in frames:
        w,h = f.size
        s = min(args.max_size / max(w,h), 1.0)
        if s != 1.0:
            f = f.resize((int(w*s), int(h*s)), Image.NEAREST)
        if args.trim_transparent:
            bbox = f.getbbox()
            if bbox: f = f.crop(bbox)
        if args.scale != 1.0:
            f = f.resize((int(f.size[0]*args.scale), int(f.size[1]*args.scale)), Image.NEAREST)
        new_frames.append(f)
    frames = new_frames

    # Dedupe via pHash + MSE
    def mse(a,b):
        a = np.asarray(a, dtype=np.float32); b = np.asarray(b, dtype=np.float32)
        return float(np.mean((a-b)**2))
    kept_frames, kept_delays, kept_hashes, phashes = [], [], [], []
    for i, f in enumerate(frames):
        ph = imagehash.phash(f)
        dup_ph = any((1 - (ph - pj)/64.0) >= args.dedupe_threshold for pj in phashes)
        dup_mse = False
        if dup_ph and args.min_mse > 0.0 and len(kept_frames) > 0:
            # compare against last kept (cheap heuristic)
            dup_mse = mse(kept_frames[-1], f) < args.min_mse
        if dup_ph and (args.min_mse == 0.0 or dup_mse):
            continue
        kept_frames.append(f); kept_delays.append(delays[i] if i < len(delays) else 0); kept_hashes.append(str(ph)); phashes.append(ph)
    frames = kept_frames; delays = kept_delays

    # Palette stats
    colors = extract_palette(frames, max_colors=256)
    from ingest_gif import write_palette_preview as _wpp  # reuse
    _wpp(colors, str(pal_dir / "swatches.png"))
    (pal_dir / "palette.json").write_text(json.dumps({"colors_rgba": [list(map(int,c)) for c in colors.tolist()], "limit": args.palette_limit}, indent=2))

    # Per-frame ops + flow (also save npz of flow and velocity normalized by delay)
    per_frame = []
    prev_rgba = None
    for idx, im in enumerate(frames):
        rgba = to_numpy_rgba(im)
        im.save(frames_dir / f"{idx:04d}.png", optimize=False)
        cv2.imwrite(str(masks_dir / f"{idx:04d}.png"), binarize_alpha_mask(rgba, thresh=args.alpha_thresh))
        cv2.imwrite(str(edges_dir / f"{idx:04d}.png"), canny_edges(rgba))
        if idx>0 and prev_rgba is not None:
            flow, mag = farneback_flow(prev_rgba, rgba)
            mag_norm = (cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)).astype("uint8")
            cv2.imwrite(str(flow_dir / f"mag_{idx:04d}.png"), mag_norm)
            if args.flow_save == "npz":
                dms = max(int(delays[idx]), 1)
                scale = 1000.0 / dms  # px per second
                vel = np.stack([flow[...,0]*scale, flow[...,1]*scale], axis=-1)
                np.savez_compressed(flow_dir / f"u_v_{idx:04d}.npz", u=flow[...,0], v=flow[...,1], delay_ms=dms, vel_u=vel[...,0], vel_v=vel[...,1])
        prev_rgba = rgba
        per_frame.append({"hash": kept_hashes[idx], "delay_ms": int(delays[idx]) if idx < len(delays) else 0, "bbox": [], "keypoints": []})

    cols, rows = map(int, args.tile)
    sheet = pack_spritesheet([f for f in frames], cols, rows, bg=bg)
    sheet_path = out_root / "spritesheet.png"; sheet.save(sheet_path)

    w,h = frames[0].size if frames else (0,0)
    meta = {
        "schema_version": "3.1",
        "name": args.name,
        "source_file": str(gif_path),
        "type": "gif",
        "fps": float(fps),
        "frame_count": len(frames),
        "size": {"width": int(w), "height": int(h)},
        "tile": {"cols": int(cols), "rows": int(rows)},
        "palette": {"colors_rgba": [list(map(int,c)) for c in colors.tolist()], "limit": args.palette_limit},
        "hashes": {"per_frame": [pf["hash"] for pf in per_frame]},
        "per_frame": per_frame,
        "paths": {"frames": str(frames_dir),"masks": str(masks_dir),"edges": str(edges_dir),"flow": str(flow_dir),"palette": str(pal_dir),"spritesheet": str(sheet_path),"depth": ""},
        "options": {"bg_color": list(bg),"scale": float(args.scale),"trim_transparent": bool(args.trim_transparent),"depth_enabled": args.depth == "on","depth_backend": "stub","alpha_thresh": int(args.alpha_thresh),"max_size": int(args.max_size),"dedupe_threshold": float(args.dedupe_threshold),"min_mse": float(args.min_mse),"flow_save": args.flow_save,"palette_limit": int(args.palette_limit)},
        "labels": [s.strip() for s in args.labels.split(",") if s.strip()],
        "source": {"url": args.source_url, "license": args.source_license, "author": args.source_author},
        "split": args.split
    }
    (out_root / "metadata.json").write_text(json.dumps(meta, indent=2))
    print(f"[OK] GIF → {out_root} | frames={len(frames)}")

if __name__ == "__main__":
    main()


def write_palette_preview(colors, path: str, swatch_size=(24,24), cols=16):
    import math
    from PIL import Image
    rows = math.ceil(len(colors) / cols)
    w, h = swatch_size[0]*cols, swatch_size[1]*rows
    out = Image.new("RGBA", (w,h), (0,0,0,0))
    i = 0
    for r in range(rows):
        for c in range(cols):
            if i < len(colors):
                sw = Image.new("RGBA", swatch_size, tuple(map(int, colors[i])))
                out.paste(sw, (c*swatch_size[0], r*swatch_size[1]))
                i += 1
    out.save(path)
