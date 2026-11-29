"""Module containing the settings scenes for the game."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..util import InputDetector
from ..constant import Color, SceneName
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class SettingScene(Scene):
    """Base class for settings scenes.

    Provides common functionality for adjusting game settings such as sound
    and accessing the admin menu.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name: SceneName

    def __init__(self, app: App) -> None:
        """Initializes the SettingScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._cursor: int
        self._setting_items = [
            "SOUND",
            "ADMIN"
        ]

        self.reset()

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the settings scene to its initial state.

        Args:
            return_to (SceneName | None, optional): Scene to return to later,
                if applicable. Defaults to None.
        """
        self._cursor = 0

    def update(self) -> None:
        """Updates the settings scene's state once per frame.

        Handles user inputs for navigating the settings menu, toggling the
        sound on and off, and entering the admin login or admin menu.
        """
        if InputDetector.is_just_pressed(InputDetector.DOWN):
            self._cursor = (self._cursor + 1) % len(self._setting_items)

        elif InputDetector.is_just_pressed(InputDetector.UP):
            self._cursor = (self._cursor - 1) % len(self._setting_items)

        if (
            InputDetector.is_just_pressed(InputDetector.RIGHT)
            or InputDetector.is_just_pressed(InputDetector.LEFT)
        ):
            if self._cursor == 0:
                self.app.is_sound_on = not self.app.is_sound_on

            if self.scene_name == SceneName.TITLE_SETTING:
                if self.app.is_sound_on:
                    pyxel.playm(1, loop=True)
                else:
                    pyxel.stop()

        if pyxel.btnp(pyxel.KEY_RETURN):
            if self._cursor == 1:
                if not self.app.is_admin_login:
                    self.app.change_scene(
                        SceneName.ADMIN_LOGIN,
                        reset=True,
                        return_to=self.scene_name
                    )
                else:
                    self.app.change_scene(
                        SceneName.ADMIN_MENU,
                        reset=True,
                        return_to=self.scene_name
                    )

    def draw(self) -> None:
        """Draws the common settings scene elements to the screen.

        Displays the settings menu items and the current status of each setting
        (e.g., SOUND < ON >).
        """
        self.draw_text_center_x(75, "SETTINGS", Color.YELLOW.value, size=22)

        base_x = 63
        start_y = 150
        line_height = 63

        for i, item in enumerate(self._setting_items):
            y = start_y + (i * line_height)

            if i == self._cursor:
                color = Color.YELLOW.value
                cursor_str = "> "
            else:
                color = Color.WHITE.value
                cursor_str = " "

            if item == "SOUND":
                status = "ON " if self.app.is_sound_on else "OFF"
                display_text = f"{item} < {status} >"
            else:
                display_text = item

            self.draw_text(
                base_x, y, f"{cursor_str}{display_text}", color, size=22
            )

        self.draw_text_center_x(
            313, "[↑/↓] SELECT [←/→] CHANGE ", Color.PINK.value, size=15
        )


class TitleSettingScene(SettingScene):
    """Settings scene accessible from the title screen.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.TITLE_SETTING

    def __init__(self, app: App) -> None:
        """Initialize the title settings scene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

    def update(self) -> None:
        """Update title settings and handle returning to the title."""
        super().update()
        if pyxel.btnp(pyxel.KEY_Q):
            self.app.change_scene(SceneName.TITLE)

    def draw(self) -> None:
        """Draw the title settings scene and its navigation instructions."""
        super().draw()
        self.draw_text_center_x(
            338, "[Q] MAIN MENU", Color.PINK.value, size=15
        )


class PlayingSettingScene(SettingScene):
    """Settings scene accessible during gameplay via the pause menu.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.PLAY_SETTING

    def __init__(self, app: App):
        """Initializes the PlayingSettingScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

    def update(self) -> None:
        """Updates the scene's state, handling return to the pause menu."""
        super().update()
        if pyxel.btnp(pyxel.KEY_Q):
            self.app.change_scene(SceneName.PAUSE)

    def draw(self) -> None:
        """Draws the scene elements, including pause menu specific controls."""
        super().draw()
        self.draw_text_center_x(
            338, "[Q] PAUSE MENU", Color.PINK.value, size=15
        )
