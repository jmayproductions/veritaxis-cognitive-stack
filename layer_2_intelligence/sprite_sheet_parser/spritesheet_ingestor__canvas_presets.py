from spritesheet_ingestor import PIXEL_ART_SCHEMA

class CanvasPresets:
    """Utility to generate canvas presets based on PIXEL_ART_SCHEMA."""

    @staticmethod
    def get_preset(system: str):
        """Retrieve canvas preset for a specific system."""
        for entry in PIXEL_ART_SCHEMA["pixel_art_schema"]["systems"]:
            if entry["system"].lower() == system.lower():
                return {
                    "resolution": entry["resolution"],
                    "palette_rules": entry["palette_rules"],
                    "sprite_size": entry["sprite_size"],
                    "animation_rules": entry["animation_rules"],
                    "constraints": entry["constraints"]
                }
        raise ValueError(f"System '{system}' not found in PIXEL_ART_SCHEMA.")

    @staticmethod
    def list_supported_systems():
        """List all systems supported in the schema."""
        return [entry["system"] for entry in PIXEL_ART_SCHEMA["pixel_art_schema"]["systems"]]

# Example usage
if __name__ == "__main__":
    print("Supported Systems:", CanvasPresets.list_supported_systems())
    nes_preset = CanvasPresets.get_preset("NES / Famicom")
    print("NES Preset:", nes_preset)
