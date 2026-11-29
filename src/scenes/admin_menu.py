"""Module containing the administrator menu scene."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..util import InputDetector
from ..constant import Color, SceneName, PlayerSpeed
from .model import Scene
if TYPE_CHECKING:
    from ..app import App

NEXT_SPEED = {
    PlayerSpeed.SLOW: PlayerSpeed.NORMAL,
    PlayerSpeed.NORMAL: PlayerSpeed.FAST,
    PlayerSpeed.FAST: PlayerSpeed.SLOW,
}
PREV_SPEED = {
    v: k for k, v in NEXT_SPEED.items()
}


class AdminMenuScene(Scene):
    """Represents the administrator menu scene.

    This scene allows administrators to control cheat mode and related
    gameplay settings.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.ADMIN_MENU

    def __init__(self, app: App) -> None:
        """Initializes the AdminMenuScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._return_to: SceneName | None
        self._cursor: int

        self._menu_items = [
            "CHEAT MODE",
            "INVINCIBLE",
            "PLAYER SPEED",
            "GHOST FREEZE"
        ]

        self.reset()

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the menu cursor and remembers the return scene.

        Args:
            return_to (SceneName | None, optional): The scene to return to
                later, if applicable. Defaults to None.
        """
        self._return_to = return_to
        self._cursor = 0

    def update(self) -> None:
        """Updates the menu and applies changes to administrator settings."""
        selectable_count = (
            len(self._menu_items) if self.app.is_cheat_mode else 1
        )

        if InputDetector.is_just_pressed(InputDetector.DOWN):
            self._cursor = (self._cursor + 1) % selectable_count
        elif InputDetector.is_just_pressed(InputDetector.UP):
            self._cursor = (self._cursor - 1) % selectable_count

        is_right = InputDetector.is_just_pressed(InputDetector.RIGHT)
        is_left = InputDetector.is_just_pressed(InputDetector.LEFT)

        if is_right or is_left:
            if self._cursor == 0:
                self.app.is_cheat_mode = not self.app.is_cheat_mode

                if not self.app.is_cheat_mode:
                    self.app.is_invincible = False
                    self.app.player_speed = PlayerSpeed.NORMAL
                    self.app.is_ghost_freeze = False

            elif self._cursor == 1:
                self.app.is_invincible = not self.app.is_invincible
            elif self._cursor == 2:
                curr = self.app.player_speed
                self.app.player_speed = (
                    NEXT_SPEED[curr] if is_right else PREV_SPEED[curr]
                )
            elif self._cursor == 3:
                self.app.is_ghost_freeze = not self.app.is_ghost_freeze

        if pyxel.btnp(pyxel.KEY_Q):
            if self._return_to:
                self.app.change_scene(self._return_to)
            else:
                self.app.change_scene(SceneName.TITLE_SETTING)

    def draw(self) -> None:
        """Draws the administrator menu and the current setting values."""
        self.draw_text_center_x(40, "ADMIN MENU", Color.YELLOW.value, size=22)

        base_x = 45
        start_y = 100
        line_height = 50

        for i, item in enumerate(self._menu_items):
            y = start_y + (i * line_height)
            is_selectable = (i == 0) or self.app.is_cheat_mode

            if i == self._cursor:
                color = Color.YELLOW.value
                cursor_str = "> "
            else:
                color = (
                    Color.WHITE.value if is_selectable else Color.GRAY.value
                )
                cursor_str = " "

            if i == 0:
                status = "ON " if self.app.is_cheat_mode else "OFF"
            elif i == 1:
                status = "ON " if self.app.is_invincible else "OFF"
            elif i == 2:
                status = f"{self.app.player_speed.name:<6}"
            elif i == 3:
                status = "ON " if self.app.is_ghost_freeze else "OFF"

            display_text = f"{item:<14} < {status} >"
            self.draw_text(
                base_x, y, f"{cursor_str}{display_text}", color, size=15
            )

        self.draw_text_center_x(
            300, "[↑/↓] SELECT  [←/→] CHANGE", Color.PINK.value, size=15
        )
        self.draw_text_center_x(
            338, "[Q] BACK", Color.PINK.value, size=15
        )
