import json
import os
from pathlib import Path
from typing import Any

CONFIG_DIR = Path.home() / ".config" / "webp-forge"
CONFIG_FILE = CONFIG_DIR / "settings.json"

DEFAULTS: dict[str, Any] = {
    "quality": 90,
    "width": 800,
    "keep_aspect": True,
    "destination_mode": "webp_folder",
    "custom_dir": "",
    "existing_files": "rename",
    "profile": "Landing Page",
    "theme": "dark",
    "parallelism": os.cpu_count() or 4,
}

PROFILES: dict[str, dict[str, Any]] = {
    "Landing Page": {"width": 800, "quality": 90},
    "WooCommerce": {"width": 1200, "quality": 90},
    "Blog": {"width": 1600, "quality": 85},
    "Thumbnail": {"width": 400, "quality": 80},
    "Personalizado": {"width": None, "quality": 90},
}


class Settings:
    def __init__(self) -> None:
        self._data: dict[str, Any] = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        if CONFIG_FILE.exists():
            try:
                saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
                self._data.update(saved)
            except (json.JSONDecodeError, OSError):
                pass

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(self._data, indent=2), encoding="utf-8")

    def get(self, key: str, fallback: Any = None) -> Any:
        return self._data.get(key, fallback if fallback is not None else DEFAULTS.get(key))

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value
        self.save()

    def update(self, data: dict[str, Any]) -> None:
        self._data.update(data)
        self.save()

    def apply_profile(self, profile_name: str) -> None:
        if profile_name in PROFILES and profile_name != "Personalizado":
            self._data.update(PROFILES[profile_name])
        self._data["profile"] = profile_name
        self.save()

    @property
    def profiles(self) -> list[str]:
        return list(PROFILES.keys())
