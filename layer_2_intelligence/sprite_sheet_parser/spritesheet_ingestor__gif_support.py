# Module for processing GIF files
from PIL import Image, ImageSequence

def process_gif(file_path):
    """
    Process a GIF file and extract its frames.

    Args:
        file_path (str): Path to the GIF file.

    Returns:
        list: A list of frames as PIL Image objects.
    """
    frames = []
    with Image.open(file_path) as gif:
        for frame in ImageSequence.Iterator(gif):
            frames.append(frame.copy())
    return frames

proc = process_gif
