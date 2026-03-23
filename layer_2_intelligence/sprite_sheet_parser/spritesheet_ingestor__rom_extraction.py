import subprocess
import os

def extract_assets_from_rom(rom_path: str, output_dir: str, tool_path: str):
    """Extract assets from a ROM using an external tool."""
    if not os.path.exists(rom_path):
        raise FileNotFoundError(f"ROM not found: {rom_path}")
    if not os.path.exists(tool_path):
        raise FileNotFoundError(f"Tool not found: {tool_path}")

    os.makedirs(output_dir, exist_ok=True)

    # Construct the command to call the external tool
    cmd = f'"{tool_path}" "{rom_path}" "{output_dir}"'
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True)

    if result.returncode != 0:
        raise RuntimeError(f"Tool failed with exit code {result.returncode}")

    print(f"Assets extracted to {output_dir}.")

# Example usage
if __name__ == "__main__":
    rom_path = "path/to/your/game.rom"
    output_dir = "output/assets"
    tool_path = "path/to/extraction_tool"
    extract_assets_from_rom(rom_path, output_dir, tool_path)
