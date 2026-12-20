import json
from pathlib import Path
import tempfile
import unittest

from Core.settings_store import AppSettings, SettingsStore


class SettingsStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary_directory.name) / "Settings.json"
        self.store = SettingsStore(self.path)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_empty_file_loads_default_settings(self) -> None:
        self.path.write_text("", encoding="utf-8")

        self.assertEqual(self.store.load_settings(), AppSettings())

    def test_saved_settings_round_trip(self) -> None:
        settings = AppSettings("12-hour", False, "Sunday")

        self.store.save_settings(settings)

        self.assertEqual(self.store.load_settings(), settings)
        self.assertEqual(
            json.loads(self.path.read_text(encoding="utf-8")),
            {
                "time_format": "12-hour",
                "show_seconds": False,
                "first_day_of_week": "Sunday",
            },
        )

    def test_invalid_json_is_reported(self) -> None:
        self.path.write_text("{invalid", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "invalid JSON"):
            self.store.load_settings()

    def test_invalid_preference_values_are_rejected(self) -> None:
        self.path.write_text(
            json.dumps({"time_format": "unsupported"}),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "Time format"):
            self.store.load_settings()


if __name__ == "__main__":
    unittest.main()
