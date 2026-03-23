
import argparse, os, json
from pathlib import Path
from PIL import Image
import numpy as np, cv2, imagehash
from typing import List, Optional, Tuple

from utils.pixel_ops import to_numpy_rgba, binarize_alpha_mask, canny_edges, extract_palette

def slice_grid(img: Image.Image, frame_w: int, frame_h: int, cols: int, rows: int, gx: int=0, gy: int=0) -> List[Image.Image]:
    frames = []
    W,H = img.size
    for r in range(rows):
        for c in range(cols):
            x0 = c*frame_w + c*gx
            y0 = r*frame_h + r*gy
            x1 = x0 + frame_w
            y1 = y0 + frame_h
            if x1>W or y1>H: continue
            frame = img.crop((x0,y0,x1,y1))
            frames.append(frame)
    return frames

def trim_outer_margins(img: Image.Image) -> Image.Image:
    rgba = np.array(img.convert("RGBA"))
    alpha = rgba[...,3]
    ys = np.where(alpha.any(axis=1))[0]
    xs = np.where(alpha.any(axis=0))[0]
    if len(xs)==0 or len(ys)==0:
        return img
    x0,x1 = xs[0], xs[-1]
    y0,y1 = ys[0], ys[-1]
    return img.crop((x0,y0,x1+1,y1+1))

def try_auto_grid(img: Image.Image, min_nonempty_ratio: float = 0.8, max_cols_rows: int = 20) -> Optional[Tuple[int,int,int,int]]:
    W, H = img.size
    rgba = np.array(img.convert("RGBA"))
    candidates = []
    for cols in range(1, max_cols_rows+1):
        fw = (W // cols)
        if fw*cols != W: continue
        for rows in range(1, max_cols_rows+1):
            fh = (H // rows)
            if fh*rows != H: continue
            non_empty = 0
            for r in range(rows):
                for c in range(cols):
                    tile = rgba[r*fh:(r+1)*fh, c*fw:(c+1)*fw, :]
                    if (tile[...,3] > 0).any():
                        non_empty += 1
            ratio = non_empty / (cols*rows + 1e-6)
            if ratio >= min_nonempty_ratio:
                candidates.append((ratio, fw, fh, cols, rows))
    if not candidates:
        return None
    candidates.sort(reverse=True, key=lambda x: x[0])
    _, fw, fh, cols, rows = candidates[0]
    return fw, fh, cols, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--frame-w", type=int)
    ap.add_argument("--frame-h", type=int)
    ap.add_argument("--cols", type=int)
    ap.add_argument("--rows", type=int)
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--min-nonempty-ratio", type=float, default=0.8)
    ap.add_argument("--ui-mask", type=str, default="")
    ap.add_argument("--gutters-x", type=int, default=0)
    ap.add_argument("--gutters-y", type=int, default=0)
    ap.add_argument("--auto-margins", action="store_true")
    ap.add_argument("--skip-invalid", action="store_true")
    ap.add_argument("--max-size", type=int, default=4096)
    ap.add_argument("--alpha-thresh", type=int, default=128)
    ap.add_argument("--labels", type=str, default="")
    ap.add_argument("--split", type=str, default="")
    ap.add_argument("--source-url", type=str, default="")
    ap.add_argument("--source-license", type=str, default="")
    ap.add_argument("--source-author", type=str, default="")
    args = ap.parse_args()

    try:
        img = Image.open(args.sheet).convert("RGBA")
    except Exception as e:
        if args.skip_invalid:
            print(f"[SKIP] {args.sheet} error: {e}")
            return
        raise

    if args.ui_mask:
        x,y,w,h = map(int, args.ui_mask.split(","))
        img = img.crop((x,y,x+w,y+h))

    if args.auto_margins:
        img = trim_outer_margins(img)

    W,H = img.size
    if max(W,H) > args.max_size:
        s = args.max_size / max(W,H)
        img = img.resize((int(W*s), int(H*s)), Image.NEAREST)

    if args.auto:
        guess = try_auto_grid(img, min_nonempty_ratio=args.min_nonempty_ratio, max_cols_rows=20)
        if guess is None:
            if args.skip_invalid:
                print(f"[SKIP] auto-grid failed for {args.sheet}")
                return
            raise SystemExit("Auto grid detection failed. Provide --frame-w/--frame-h/--cols/--rows.")
        frame_w, frame_h, cols, rows = guess
    else:
        if not all([args.frame_w, args.frame_h, args.cols, args.rows]):
            raise SystemExit("Provide --frame-w, --frame-h, --cols, --rows or use --auto.")
        frame_w, frame_h, cols, rows = args.frame_w, args.frame_h, args.cols, args.rows

    frames = slice_grid(img, frame_w, frame_h, cols, rows, gx=args.gutters_x, gy=args.gutters_y)

    out_root = Path(args.out) / args.name
    frames_dir = out_root / "frames"; masks_dir = out_root / "masks"; edges_dir = out_root / "edges"; pal_dir = out_root / "palette"
    for d in [frames_dir, masks_dir, edges_dir, pal_dir]: d.mkdir(parents=True, exist_ok=True)

    per_frame = []
    for i, f in enumerate(frames):
        f.save(frames_dir / f"{i:04d}.png")
        rgba = to_numpy_rgba(f)
        cv2.imwrite(str(masks_dir / f"{i:04d}.png"), binarize_alpha_mask(rgba, thresh=args.alpha_thresh))
        cv2.imwrite(str(edges_dir / f"{i:04d}.png"), canny_edges(rgba))
        per_frame.append({"hash": str(imagehash.phash(f)), "delay_ms": 0, "bbox": [], "keypoints": []})

    colors = extract_palette(frames, max_colors=256)
    from ingest_gif import write_palette_preview as _wpp
    _wpp(colors, str(pal_dir / "swatches.png"))
    (pal_dir / "palette.json").write_text(json.dumps({"colors_rgba": [list(map(int,c)) for c in colors.tolist()]}, indent=2))

    w,h = frames[0].size if frames else (0,0)
    meta = {
        "schema_version": "3.1",
        "name": args.name,
        "source_file": str(Path(args.sheet)),
        "type": "sheet",
        "frame_count": len(frames),
        "size": {"width": int(w), "height": int(h)},
        "sheet_grid": {"cols": int(cols), "rows": int(rows), "frame_w": int(frame_w), "frame_h": int(frame_h), "gutters_x": int(args.gutters_x), "gutters_y": int(args.gutters_y)},
        "palette": {"colors_rgba": [list(map(int,c)) for c in colors.tolist()]},
        "hashes": {"per_frame": [pf["hash"] for pf in per_frame]},
        "per_frame": per_frame,
        "paths": {"frames": str(frames_dir),"masks": str(masks_dir),"edges": str(edges_dir),"flow": "","palette": str(pal_dir),"spritesheet": str(Path(args.sheet)),"depth": ""},
        "options": {"bg_color": [0,0,0,0],"scale": 1.0,"trim_transparent": False,"depth_enabled": False,"depth_backend": "","alpha_thresh": int(args.alpha_thresh),"max_size": int(args.max_size)},
        "labels": [s.strip() for s in args.labels.split(",") if s.strip()],
        "source": {"url": args.source_url, "license": args.source_license, "author": args.source_author},
        "split": args.split
    }
    (out_root / "metadata.json").write_text(json.dumps(meta, indent=2))
    print(f"[OK] SHEET → {out_root} (grid {cols}x{rows}, frame {frame_w}x{frame_h}, gutters {args.gutters_x}x{args.gutters_y})")

if __name__ == "__main__":
    main()
