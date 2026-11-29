"""Module containing the TitleScene class for the game's title screen."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..util import InputDetector
from ..constant import Color, SceneName, PlayerSpeed
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class TitleScene(Scene):
    """Represents the title screen scene of the game.

    This scene allows the user to navigate the main menu and select options
    such as starting the game, viewing the ranking, reading the tutorial,
    changing settings, or exiting the application.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.TITLE

    def __init__(self, app: App) -> None:
        """Initializes the TitleScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._menu_items = [
            "START GAME",
            "SCORE RANKING",
            "HOW TO PLAY",
            "SETTINGS",
            "EXIT"
        ]
        self._cursor = 0
        self._is_music_started = False

    def update(self) -> None:
        """Updates the title scene's state once per frame.

        Handles background music playback and processes user inputs for menu
        navigation and scene transitions.
        """
        if not self._is_music_started:
            if self.app.is_sound_on:
                pyxel.playm(1, loop=True)

            self._is_music_started = True

        if InputDetector.is_just_pressed(InputDetector.DOWN):
            self._cursor = (self._cursor + 1) % len(self._menu_items)

        elif InputDetector.is_just_pressed(InputDetector.UP):
            self._cursor = (self._cursor - 1) % len(self._menu_items)

        if pyxel.btnp(pyxel.KEY_RETURN):
            if self._cursor == 0:
                pyxel.stop()
                self.app.change_scene(SceneName.PLAY, reset=True)
            elif self._cursor == 1:
                self.app.change_scene(SceneName.RANKING, reset=True)
            elif self._cursor == 2:
                self.app.change_scene(SceneName.TUTORIAL)
            elif self._cursor == 3:
                self.app.change_scene(SceneName.TITLE_SETTING, reset=True)
            elif self._cursor == 4:
                pyxel.quit()

    def draw(self) -> None:
        """Draws the title scene elements to the screen.

        Renders the game title and the interactive menu items, highlighting
        the currently selected option based on the cursor position.
        """
        self.draw_text_center_x(30, "PAC-MAN", Color.YELLOW.value, 38)

        base_x = 50
        start_y = 113
        line_height = 50

        for i, item in enumerate(self._menu_items):
            y = start_y + (i * line_height)

            if i == self._cursor:
                color = Color.YELLOW.value
                cursor_str = "> "
            else:
                color = Color.WHITE.value
                cursor_str = " "

            self.draw_text(base_x, y, f"{cursor_str}{item}", color, size=22)

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the scene to its initial state.

        Args:
            return_to (SceneName | None, optional): Scene to return to later,
                if applicable. Defaults to None.
        """
        self._cursor = 0
        self._is_music_started = False
        self.app.is_admin_login = False
        self.app.is_cheat_mode = False
        self.app.is_ghost_freeze = False
        self.app.is_invincible = False
        self.app.player_speed = PlayerSpeed.NORMAL
