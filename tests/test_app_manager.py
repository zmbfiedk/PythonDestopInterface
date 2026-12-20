import unittest
from unittest.mock import Mock, patch

from Core.app_manager import APP_LAUNCHERS, launch_app


class AppManagerTests(unittest.TestCase):
    def test_games_are_registered_as_individual_apps(self) -> None:
        self.assertEqual(
            {name for name in APP_LAUNCHERS if name in {"Snake", "Pong", "Car Game"}},
            {"Snake", "Pong", "Car Game"},
        )

    def test_launch_app_dispatches_to_selected_game(self) -> None:
        parent = Mock()
        launcher = Mock(return_value="game window")

        with patch.dict(APP_LAUNCHERS, {"Snake": launcher}):
            result = launch_app("Snake", parent)

        self.assertEqual(result, "game window")
        launcher.assert_called_once_with(parent)


if __name__ == "__main__":
    unittest.main()
