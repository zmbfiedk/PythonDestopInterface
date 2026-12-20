from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Optional

from Core.app_paths import get_data_directory
from theme import THEME_NAMES


@dataclass(frozen=True)
class AppSettings:
    time_format: str = "24-hour"
    show_seconds: bool = True
    first_day_of_week: str = "Monday"
    theme: str = "Paper"


class SettingsStore:
    """Load and save the application's local preferences."""

    _TIME_FORMATS = ("12-hour", "24-hour")
    _WEEK_START_DAYS = ("Monday", "Sunday")

    def __init__(self, path: Optional[Path] = None):
        self.path = (
            Path(path)
            if path is not None
            else get_data_directory() / "Settings.json"
        )

    def load_settings(self) -> AppSettings:
        try:
            serialized_settings = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return AppSettings()

        if not serialized_settings.strip():
            return AppSettings()

        try:
            values = json.loads(serialized_settings)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Settings file contains invalid JSON: {error.msg}"
            ) from error

        if not isinstance(values, dict):
            raise ValueError("Settings file must contain a JSON object.")

        settings = AppSettings(
            time_format=values.get("time_format", AppSettings.time_format),
            show_seconds=values.get("show_seconds", AppSettings.show_seconds),
            first_day_of_week=values.get(
                "first_day_of_week",
                AppSettings.first_day_of_week,
            ),
            theme=values.get("theme", AppSettings.theme),
        )
        self._validate(settings)
        return settings

    def save_settings(self, settings: AppSettings) -> None:
        if not isinstance(settings, AppSettings):
            raise ValueError("Settings must be an AppSettings instance.")
        self._validate(settings)

        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(asdict(settings), indent=2) + "\n",
            encoding="utf-8",
        )

    @classmethod
    def _validate(cls, settings: AppSettings) -> None:
        if settings.time_format not in cls._TIME_FORMATS:
            raise ValueError("Time format must be 12-hour or 24-hour.")
        if not isinstance(settings.show_seconds, bool):
            raise ValueError("Show seconds must be a boolean.")
        if settings.first_day_of_week not in cls._WEEK_START_DAYS:
            raise ValueError("Week must start on Monday or Sunday.")
        if settings.theme not in THEME_NAMES:
            raise ValueError(
                f"Theme must be one of: {', '.join(THEME_NAMES)}."
            )
