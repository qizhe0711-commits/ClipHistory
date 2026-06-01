# 配置管理模块：读写 %APPDATA%\ClipHistory\config.json
import json
import os


APP_NAME = "ClipHistory"
APPDATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), APP_NAME)
CONFIG_PATH = os.path.join(APPDATA_DIR, "config.json")

DEFAULTS = {
    "retention_days": 3,
    "autostart": False,
    "window_x": None,
    "window_y": None,
    "window_width": 380,
    "window_height": 600,
}


class Settings:
    def __init__(self, config_path: str = CONFIG_PATH):
        self._path = config_path
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        self._data: dict = {}
        self._load()

    def _load(self) -> None:
        if os.path.exists(self._path):
            try:
                with open(self._path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._data = {}
        for key, value in DEFAULTS.items():
            self._data.setdefault(key, value)

    def get(self, key: str):
        return self._data.get(key, DEFAULTS.get(key))

    def set(self, key: str, value) -> None:
        self._data[key] = value
        self.save()

    def save(self) -> None:
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)
