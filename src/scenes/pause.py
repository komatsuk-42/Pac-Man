from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..util import InputDetector
from ..constant import Color, SceneName
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class PauseScene(Scene):
    """Pause screen scene."""

    scene_name = SceneName.PAUSE

    def __init__(self, app: App) -> None:
        """Initialize the pause scene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._menu_items = [
                    "RESUME",
                    "SETTINGS",
                    "MAIN MENU"
                ]
        self._cursor: int

        self.reset()

    def update(self) -> None:
        """Update the pause menu and process navigation inputs."""
        if InputDetector.is_just_pressed(InputDetector.DOWN):
            self._cursor = (self._cursor + 1) % len(self._menu_items)

        elif InputDetector.is_just_pressed(InputDetector.UP):
            self._cursor = (self._cursor - 1) % len(self._menu_items)

        if pyxel.btnp(pyxel.KEY_RETURN):
            if self._cursor == 0:
                self.app.change_scene(SceneName.PLAY)
            elif self._cursor == 1:
                self.app.change_scene(SceneName.PLAY_SETTING, reset=True)
            elif self._cursor == 2:
                self.app.change_scene(SceneName.TITLE, reset=True)

        elif pyxel.btnp(pyxel.KEY_Q):
            self.app.change_scene(SceneName.PLAY)

    def draw(self) -> None:
        """Draw the paused game and the pause menu."""
        self.app.scenes[SceneName.PLAY].draw()

        pyxel.rect(131, 63, 188, 250, Color.BLACK.value)
        pyxel.rectb(131, 63, 188, 250, Color.WHITE.value)
        self.draw_text_center_x(87, "PAUSE", Color.PINK.value, size=22)

        base_x = 144
        start_y = 144
        line_height = 56

        for i, item in enumerate(self._menu_items):
            y = start_y + (i * line_height)

            if i == self._cursor:
                cursor_str = "> "
                color = Color.YELLOW.value
            else:
                cursor_str = " "
                color = Color.WHITE.value

            self.draw_text(base_x, y, f"{cursor_str}{item}", color, 15)

    def reset(self, return_to: SceneName | None = None) -> None:
        """Reset the pause menu cursor.

        Args:
            return_to (SceneName | None, optional): The scene to return to
                later, if applicable. Defaults to None.
        """
        self._cursor = 0
