
# Module: SaveLoadEngine

import json
from pathlib import Path

class SaveData:
    def __init__(self):
        self.data = {
            "flags": {},
            "values": {},
            "custom": {}
        }

    def set_flag(self, key, val=True):
        self.data["flags"][key] = val

    def get_flag(self, key):
        return self.data["flags"].get(key, False)

    def set_value(self, key, val):
        self.data["values"][key] = val

    def get_value(self, key):
        return self.data["values"].get(key, 0)

    def set_custom(self, section, key, val):
        if section not in self.data["custom"]:
            self.data["custom"][section] = {}
        self.data["custom"][section][key] = val

    def get_custom(self, section, key):
        return self.data["custom"].get(section, {}).get(key)


class SaveManager:
    def __init__(self, save_path="savegame.json"):
        self.save_path = Path(save_path)
        self.save_data = SaveData()

    def save_to_file(self):
        with open(self.save_path, 'w') as f:
            json.dump(self.save_data.data, f, indent=4)

    def load_from_file(self):
        if not self.save_path.exists():
            return False
        with open(self.save_path, 'r') as f:
            self.save_data.data = json.load(f)
        return True
