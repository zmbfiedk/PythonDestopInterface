import os
from pathlib import Path
import sys
import unittest
from unittest import mock

from Core.app_paths import APP_NAME, get_data_directory


class AppPathsTests(unittest.TestCase):
    def test_source_run_uses_project_data_directory(self):
        expected = Path(__file__).resolve().parents[1] / "Data"
        self.assertEqual(get_data_directory(), expected)

    def test_frozen_windows_run_uses_roaming_appdata(self):
        with mock.patch.object(sys, "frozen", True, create=True):
            with mock.patch.object(sys, "platform", "win32"):
                with mock.patch.dict(os.environ, {"APPDATA": "C:/Users/Test/AppData/Roaming"}):
                    self.assertEqual(
                        get_data_directory(),
                        Path("C:/Users/Test/AppData/Roaming") / APP_NAME,
                    )


if __name__ == "__main__":
    unittest.main()
