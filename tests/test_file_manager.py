import unittest

from Apps.file_manager import (
    VIRTUAL_WORKSPACE,
    _parse_location,
    list_virtual_directory,
)


class FileManagerTests(unittest.TestCase):
    def test_workspace_lists_only_sample_entries(self) -> None:
        entries = list_virtual_directory(())

        self.assertEqual(
            [entry.name for entry in entries],
            ["Applications", "Documents", "Downloads", "Welcome.txt"],
        )
        self.assertTrue(all(entry.kind != "File" for entry in entries))

        documents = list_virtual_directory(("Documents",))
        self.assertTrue(all(entry.kind == "Sample file" for entry in documents))

    def test_applications_folder_links_to_builtin_apps(self) -> None:
        entries = list_virtual_directory(("Applications",))

        self.assertEqual(
            {entry.app_name for entry in entries},
            {
                "Calculator",
                "Calendar",
                "Clock",
                "File Manager",
                "Games",
                "Notes",
                "Pong",
                "Settings",
                "Snake",
                "Car Game",
            },
        )
        self.assertTrue(all(entry.kind == "Application" for entry in entries))

    def test_paths_are_limited_to_sample_workspace(self) -> None:
        self.assertEqual(
            _parse_location("Workspace / Documents"),
            ("Documents",),
        )
        self.assertIsNone(_parse_location("C:\\Users\\someone\\Documents"))
        with self.assertRaisesRegex(ValueError, "demo workspace"):
            list_virtual_directory(("Users", "someone"))

        self.assertIn((), VIRTUAL_WORKSPACE)


if __name__ == "__main__":
    unittest.main()
