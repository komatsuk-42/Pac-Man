"""Module containing the tutorial scene."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..constant import SceneName, Color
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class TutorialScene(Scene):
    """Represents the tutorial scene.

    This scene displays the game's objective, controls, and basic rules.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.TUTORIAL

    def __init__(self, app: App) -> None:
        """Initializes the TutorialScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

    def update(self) -> None:
        """Updates the tutorial scene and handles returning to the title."""
        if pyxel.btnp(pyxel.KEY_Q):
            self.app.change_scene(SceneName.TITLE)

    def draw(self) -> None:
        """Draws the tutorial content and navigation instructions."""
        self.draw_text_center_x(
            25, "HOW TO PLAY", Color.YELLOW.value, size=22
        )

        self.draw_text_center_x(
            75, "■ 目的 (GOAL) ■", Color.LIGHT_BLUE.value, size=18
        )
        self.draw_text_center_x(
            105, "すべての「パックガム」を食べるとクリア！", Color.WHITE.value, size=15
        )

        self.draw_text_center_x(
            155, "■ 操作 (CONTROLS) ■", Color.LIGHT_BLUE.value, size=18
        )
        self.draw_text_center_x(
            185, "移動 : 方向キー または [W][A][S][D]", Color.WHITE.value, size=15
        )

        self.draw_text_center_x(
            235, "■ ルール (RULES) ■", Color.LIGHT_BLUE.value, size=18
        )
        self.draw_text_center_x(
            265, "ゴースト(敵)に捕まるとミスになるぞ。", Color.WHITE.value, size=15
        )

        self.draw_text_center_x(
            295, "「スーパーパックガム」を食べると一定時間パワーアップ！", Color.ORANGE.value, size=15
        )
        self.draw_text_center_x(
            320, "青くなったゴーストを追いかけて反撃しよう！", Color.ORANGE.value, size=15
        )

        self.draw_text_center_x(
            350, "[Q] MAIN MENU", Color.PINK.value, size=15
        )

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the tutorial scene.

        Args:
            return_to (SceneName | None, optional): The scene to return to
                later, if applicable. Defaults to None.
        """
        pass
