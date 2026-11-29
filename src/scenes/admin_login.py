"""Module containing the admin login scene."""

from typing import TYPE_CHECKING

import pyxel

from ..constant import Color, SceneName
from ..util import TextField
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class AdminLoginScene(Scene):
    """Represents the administrator login scene.

    This scene validates the administrator password and handles transitions
    to the admin menu or the previous settings scene.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.ADMIN_LOGIN

    def __init__(self, app: 'App') -> None:
        """Initializes the AdminLoginScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._text_field = TextField(max_length=10)
        self._show_error: bool
        self._return_to: SceneName | None

        self.reset()

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the login form and the scene's error state.

        Args:
            return_to (SceneName | None, optional): The scene to return to
                later, if applicable. Defaults to None.
        """
        self._return_to = return_to
        self._text_field.reset()
        self._show_error = False

    def update(self) -> None:
        """Updates the login scene and processes password input."""
        self._text_field.update()

        if not self._text_field.is_empty() and pyxel.btnp(pyxel.KEY_BACKSPACE):
            self._show_error = False

        if pyxel.btnp(pyxel.KEY_RETURN):
            if not self._text_field.is_empty():
                if self._text_field.text == "42TOKYO":
                    self.app.is_admin_login = True
                    self._show_error = False
                    self._text_field.reset()
                    self.app.change_scene(
                        SceneName.ADMIN_MENU,
                        reset=True,
                        return_to=self._return_to
                    )
                else:
                    self._show_error = True
                    self._text_field.reset()

        if pyxel.btnp(pyxel.KEY_Q):
            if self._return_to:
                self.app.change_scene(self._return_to)
            else:
                self.app.change_scene(SceneName.TITLE_SETTING)

    def draw(self) -> None:
        """Draws the password input form and login status messages."""
        self.draw_text_center_x(
            80, "ADMIN ACCESS", Color.YELLOW.value, size=22
        )
        self.draw_text_center_x(
            140, "ENTER THE PASSWORD:", Color.WHITE.value, size=15
        )

        cursor_char = "_" if pyxel.frame_count % 30 < 15 else " "
        display_text = self._text_field.get_display_text(
                                        is_password=True
                                    ) + cursor_char
        self.draw_text_center_x(
            190, display_text, Color.LIGHT_BLUE.value, size=22
        )

        if self._show_error:
            self.draw_text_center_x(
                230, "INCORRECT PASSWORD", Color.RED.value, size=15
            )

        self.draw_text_center_x(
            320, "[ENTER] SUBMIT   [Q] BACK", Color.GRAY.value, size=15
        )
