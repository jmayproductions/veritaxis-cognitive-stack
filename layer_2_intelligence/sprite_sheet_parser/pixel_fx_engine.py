
class PixelFXEngine:
    """Handles FX overlays: smears, ghost trails, impact flashes."""

    def __init__(self, enable_smears=True, enable_trails=True, enable_flashes=True):
        self.enable_smears = enable_smears
        self.enable_trails = enable_trails
        self.enable_flashes = enable_flashes

    def apply_smear(self, frame, f_idx):
        """Simulate smear effect for fast motion."""
        return f"✨ Frame {f_idx}: Smear effect applied"

    def apply_trail(self, frame, f_idx):
        """Simulate ghost trail effect."""
        return f"✨ Frame {f_idx}: Ghost trail applied"

    def apply_flash(self, frame, f_idx):
        """Simulate impact flash effect."""
        return f"✨ Frame {f_idx}: Impact flash triggered"

    def run_all(self, frames):
        results = []
        for f_idx, frame in enumerate(frames):
            if self.enable_smears:
                results.append(self.apply_smear(frame, f_idx))
            if self.enable_trails:
                results.append(self.apply_trail(frame, f_idx))
            if self.enable_flashes and f_idx % 4 == 0:  # every 4th frame = flash
                results.append(self.apply_flash(frame, f_idx))
        return results
