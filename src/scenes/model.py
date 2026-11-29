from __future__ import annotations
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

from ..constant import SceneName
if TYPE_CHECKING:
    from ..app import App


class Scene(ABC):
    """
    Base class for all scenes.
    Every scene must implement update() and draw() methods.
    """
    scene_name: SceneName

    def __init__(self, app: App) -> None:
        """Initialize the scene with its parent application.

        Args:
            app (App): The main application instance managing the game state.
        """
        self.app = app

    @abstractmethod
    def update(self) -> None:
        """Update the scene by one frame."""
        ...

    @abstractmethod
    def draw(self) -> None:
        """Draw the scene."""
        ...

    @abstractmethod
    def reset(self, return_to: SceneName | None = None) -> None:
        """Reset the scene to its initial state.

        Args:
            return_to (SceneName | None, optional): The scene to return to
                later, if applicable. Defaults to None.
        """
        ...

    def draw_text(
            self, x: int, y: int, text: str, col: int, size: int | None = None
         ) -> None:
        """Draw text through the application's text writer.

        Args:
            x (int): Horizontal position of the text.
            y (int): Vertical position of the text.
            text (str): Text to draw.
            col (int): Pyxel color index used for rendering.
            size (int | None, optional): Font size to use. Defaults to None.
        """
        self.app.writer.draw_text(x, y, text, col, size=size)

    def draw_text_center_x(
            self, y: int,
            text: str,
            col: int,
            size: int | None = None,
            cx: int | None = None
         ) -> None:
        """Draw text centered around a horizontal coordinate.

        Args:
            y (int): Vertical position of the text.
            text (str): Text to draw.
            col (int): Pyxel color index used for rendering.
            size (int | None, optional): Font size to use. Defaults to None.
            cx (int | None, optional): Horizontal center position.
                Defaults to None.
        """
        self.app.writer.draw_text_center_x(y, text, col, size, cx)
