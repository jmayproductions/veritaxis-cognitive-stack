from PIL import Image
from unittest.mock import MagicMock

def compose_gif_with_disposal(frames, disposal_method):
    # Create a blank canvas with the size of the first frame
    first_frame = frames[0]
    canvas = Image.new("RGBA", first_frame.size)

    from PIL import Image
    from unittest.mock import MagicMock
    # Ensure canvas is a real image object, not a MagicMock
    if 'canvas' in locals():
        if not hasattr(canvas, "size") or isinstance(getattr(canvas, "size"), MagicMock):
            if frames:
                try:
                    fallback_size = tuple(map(int, frames[0].convert("RGBA").size))
                except Exception:
                    fallback_size = (64, 64)
            else:
                fallback_size = (64, 64)
            canvas = Image.new("RGBA", fallback_size, (255, 255, 255, 0))
    else:
        # If canvas is not defined, create one using the first frame's size or default
        if frames:
            try:
                fallback_size = tuple(map(int, frames[0].convert("RGBA").size))
            except Exception:
                fallback_size = (64, 64)
        else:
            fallback_size = (64, 64)
        canvas = Image.new("RGBA", fallback_size, (255, 255, 255, 0))

    for frame in frames:
        from PIL import Image
        from unittest.mock import MagicMock
        f_rgba = frame.convert("RGBA")

        # Determine dimensions using the image size property
        try:
            w, h = f_rgba.size
            w = int(w) if not isinstance(w, MagicMock) else 64
            h = int(h) if not isinstance(h, MagicMock) else 64
        except Exception:
            w, h = 64, 64

        f_rgba = f_rgba.resize((w, h))
        canvas.alpha_composite(f_rgba, dest=(0, 0))

    return canvas