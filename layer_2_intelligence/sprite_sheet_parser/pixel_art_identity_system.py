
class PixelArtIdentitySystem:
    """Defines what counts as 'true pixel art' and validates generated frames."""

    def __init__(self, grid_size: int = 1, max_palette: int = 16, allow_subpixel: bool = False):
        self.grid_size = grid_size
        self.max_palette = max_palette
        self.allow_subpixel = allow_subpixel

    def validate_grid_alignment(self, frames):
        """Ensure all pixels are snapped to the grid."""
        for f_idx, frame in enumerate(frames):
            for y, row in enumerate(frame):
                for x, px in enumerate(row):
                    if x % self.grid_size != 0 or y % self.grid_size != 0:
                        return False, f"❌ Frame {f_idx}: Pixel off-grid at ({x}, {y})"
        return True, "✅ All pixels aligned to grid"

    def validate_palette(self, frames):
        """Ensure palette does not exceed max colors."""
        colors = set()
        for frame in frames:
            for row in frame:
                for px in row:
                    colors.add(px)
        if len(colors) > self.max_palette:
            return False, f"⚠️ Palette exceeds {self.max_palette} colors ({len(colors)} found)"
        return True, "✅ Palette within allowed limits"

    def validate_resolution(self, width: int, height: int):
        """Ensure resolution is manageable for pixel readability."""
        if width > 512 or height > 512:
            return False, f"⚠️ Resolution too high for pixel readability ({width}x{height})"
        return True, "✅ Resolution acceptable"

    def run_all(self, frames):
        """Run all checks on given frames."""
        results = []
        ok1, msg1 = self.validate_grid_alignment(frames)
        results.append(msg1)
        ok2, msg2 = self.validate_palette(frames)
        results.append(msg2)
        # Assume all frames same size
        if frames:
            width, height = len(frames[0][0]), len(frames[0])
            ok3, msg3 = self.validate_resolution(width, height)
            results.append(msg3)
        return results
