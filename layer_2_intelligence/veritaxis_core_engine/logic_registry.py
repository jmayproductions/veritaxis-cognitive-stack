import json
import os
import glob

# Relative path to the logic registry JSON
LOGIC_REGISTRY_PATH = os.path.join("logic", "logic_registry.json")

def load_logic_module(name, fallback=None):
    """
    Loads the logic module contents by name from the logic registry.

    Args:
        name (str): Logic system name (e.g. 'ESA-100+')
        fallback (str | None): Optional fallback system name if not found

    Returns:
        str: Contents of the corresponding .md file

    Raises:
        FileNotFoundError: If registry or file is missing
        ValueError: If logic system is not registered
    """
    if not os.path.exists(LOGIC_REGISTRY_PATH):
        raise FileNotFoundError(f"Logic registry not found: {LOGIC_REGISTRY_PATH}")

    with open(LOGIC_REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)

    path = registry.get(name) or registry.get(fallback)
    if not path:
        raise ValueError(f"No registered logic for: {name}")

    full_path = os.path.abspath(path)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"Logic module file not found at: {full_path}")

    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()

def register_logic(name, path, overwrite=True):
    """
    Registers a logic module name → file path into the registry.

    Args:
        name (str): System name (e.g. 'NPRS')
        path (str): Path to logic file (relative or absolute)
        overwrite (bool): Allow overwriting existing entry (default: True)

    Raises:
        FileExistsError: If entry exists and overwrite=False
        ValueError: If file is not a .md file
    """
    if not path.lower().endswith(".md"):
        raise ValueError("Only .md files can be registered")

    registry_path = LOGIC_REGISTRY_PATH
    os.makedirs(os.path.dirname(registry_path), exist_ok=True)

    if os.path.exists(registry_path):
        with open(registry_path, "r", encoding="utf-8") as f:
            registry = json.load(f)
    else:
        registry = {}

    path = os.path.relpath(path).replace("\\", "/")

    if name in registry and not overwrite:
        raise FileExistsError(f"{name} already registered at {registry[name]}")

    registry[name] = path

    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)
    print(f"[✓] Registered: {name} → {path}")

def reverse_lookup(path):
    """
    Returns the logic system name for a given file path.

    Args:
        path (str): File path to search for

    Returns:
        str | None: Logic system name if found, else None
    """
    if not os.path.exists(LOGIC_REGISTRY_PATH):
        return None
    with open(LOGIC_REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)
    for name, val in registry.items():
        if os.path.abspath(val) == os.path.abspath(path):
            return name
    return None

def register_bulk(logic_dict, overwrite=True):
    """
    Registers multiple logic modules from a dictionary.

    Args:
        logic_dict (dict): {name: path} pairs
        overwrite (bool): Overwrite existing entries (default: True)
    """
    for name, path in logic_dict.items():
        register_logic(name, path, overwrite=overwrite)

def register_from_folder(folder_path, overwrite=True):
    """
    Auto-register all .md files in a folder (recursively).
    Uses file stem as name (e.g., 'esa_schema.md' → 'esa_schema')

    Args:
        folder_path (str): Folder to scan
        overwrite (bool): Overwrite existing entries (default: True)
    """
    md_files = glob.glob(os.path.join(folder_path, "**", "*.md"), recursive=True)
    for path in md_files:
        name = os.path.splitext(os.path.basename(path))[0]
        register_logic(name, path, overwrite=overwrite)
