from PIL import Image, ImageSequence

def export_spritesheet_to_engine(frames, system_type):
    """Export the sprite sheet to a game engine format."""
    # Example: Save frames as a single sprite sheet
    if frames:
        sheet_width = sum(frame.width for frame in frames)
        sheet_height = max(frame.height for frame in frames)
        sprite_sheet = Image.new("RGBA", (sheet_width, sheet_height))

        x_offset = 0
        for frame in frames:
            sprite_sheet.paste(frame, (x_offset, 0))
            x_offset += frame.width

        sprite_sheet.save(f"spritesheet_{system_type}.png")

def export_animation_to_gif(frames, gif_path):
    """Export the animation frames to a GIF file."""
    if frames:
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            optimize=False,
            duration=100,
            loop=0,
        )
