import os
from typing import List
from PIL import Image

def extract_frames_from_gif(gif_path: str, output_dir: str) -> List[str]:
    """Extract frames from a GIF and save them as PNGs."""
    if not os.path.exists(gif_path):
        raise FileNotFoundError(f"GIF not found: {gif_path}")

    os.makedirs(output_dir, exist_ok=True)

    with Image.open(gif_path) as gif:
        frame_paths = []
        for frame_number in range(gif.n_frames):
            gif.seek(frame_number)
            frame = gif.convert("RGBA")
            frame_path = os.path.join(output_dir, f"frame_{frame_number:03d}.png")
            frame.save(frame_path, format="PNG")
            frame_paths.append(frame_path)

    print(f"Extracted {len(frame_paths)} frames from {gif_path} to {output_dir}.")
    return frame_paths

# Example usage
if __name__ == "__main__":
    gif_path = "path/to/your/pixel_art.gif"
    output_dir = "output/frames"
    extract_frames_from_gif(gif_path, output_dir)
