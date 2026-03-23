import argparse
from ingest import load_image, detect_format
from slice import slice_blob, slice_grid
from export import export_frames


def main():
    parser = argparse.ArgumentParser(description="Universal Sprite Sheet Ingestor")
    parser.add_argument("image", help="Path to sprite sheet image")
    parser.add_argument("--out", default="output_frames", help="Output directory for frames")
    parser.add_argument("--grid", nargs=2, type=int, metavar=("HEIGHT", "WIDTH"), help="Grid frame size (for grid-based sheets)")
    args = parser.parse_args()

    img = load_image(args.image)
    fmt = detect_format(img)
    print(f"Detected format: {fmt}")

    if fmt == "blob":
        frames = slice_blob(img)
    elif fmt == "grid":
        if not args.grid:
            print("Grid frame size required for grid-based sheets.")
            return
        frames = slice_grid(img, tuple(args.grid))
    else:
        print("Unknown format.")
        return

    export_frames(frames, args.out)
    print(f"Exported {len(frames)} frames to {args.out}")

if __name__ == "__main__":
    main()
