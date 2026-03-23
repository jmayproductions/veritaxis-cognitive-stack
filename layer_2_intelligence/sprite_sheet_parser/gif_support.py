def get_gif_metadata(image):
    try:
        width = int(image.width)
    except Exception:
        width = 0
    try:
        height = int(image.height)
    except Exception:
        height = 0
    metadata = {
        "width": width,
        "height": height,
        "duration": image.info.get("duration", 0)
    }
    return metadata