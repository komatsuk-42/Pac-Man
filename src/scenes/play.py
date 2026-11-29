"""Module containing the PlayScene class for the main gameplay."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..constant import SceneName, StageState
from ..gameplay import Stage
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class PlayScene(Scene):
    """Represents the main gameplay scene.

    This scene manages the core game loop, including stages, player score,
    lives, cheat modes, and scene transitions based on gameplay outcomes
    (e.g., winning, losing, or pausing).

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
        lives (int): The current number of remaining lives for the player.
        is_no_miss (bool): Whether the player has avoided losing a life.
        is_extra_stage (bool): Whether the current stage is an extra stage.
        stages (list[Stage]): A list of Stage instances for the current game.
        stage_index (int): The index of the currently active stage.
        stage (Stage): The currently active Stage instance.
    """

    scene_name = SceneName.PLAY

    def __init__(self, app: App) -> None:
        """Initializes the PlayScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

        self._score: int
        self.lives: int

        self.is_no_miss: bool
        self.is_extra_stage: bool

        self.stages: list[Stage]
        self.stage_index: int
        self.stage: Stage

        self.reset()

    @property
    def score(self) -> int:
        """int: The player's current score."""
        return self._score

    @score.setter
    def score(self, value: int) -> None:
        """Set the player's score, capped at the maximum displayable value.

        Args:
            value (int): The score to assign to the player.
        """
        self._score = min(value, 9999999)

    def update(self) -> None:
        """Updates the gameplay scene's state once per frame.

        Handles inputs for pausing and cheat mode actions. Manages stage
        progression, including clearing stages, transitioning to extra stages
        or movies, and handling player misses or game overs.
        """
        if pyxel.btnp(pyxel.KEY_P):
            pyxel.stop()
            self.stage._current_bgm = None
            self.app.change_scene(SceneName.PAUSE, reset=True)
            return

        # チートモード
        if self.app.is_cheat_mode and pyxel.btnp(pyxel.KEY_E):
            self.lives += 1
        elif self.app.is_cheat_mode and pyxel.btnp(pyxel.KEY_N):
            pyxel.stop()
            self.stage._current_bgm = None
            self.stage.state = StageState.CLEAR

        # 通常処理
        if self.stage.state == StageState.CLEAR:
            self.stage_index += 1

            if self.stage_index >= len(self.stages):

                # Extra Stage
                if len(self.stages) >= 10 and self.is_no_miss:
                    self.is_extra_stage = True
                    self.is_no_miss = False
                    self.stages.append(Stage(self, self.stage_index))

                else:
                    pyxel.stop()
                    self.app.change_scene(SceneName.WIN, reset=True)
                    return

            self.stage = self.stages[self.stage_index]

            # ステージ間アニメへ
            if self.stage_index % 2 == 0:
                pyxel.stop()
                self.app.change_scene(SceneName.MOVIE, reset=True)
                return

        elif self.stage.state == StageState.MISS:
            self.is_no_miss = False
            self.lives -= 1
            if self.lives == 0:
                pyxel.stop()
                self.app.change_scene(SceneName.LOSE, reset=True)
                return
            self.stage.reset()

        self.stage.update()

    def draw(self) -> None:
        """Draws the current stage and its elements to the screen."""
        self.stage.draw()

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the gameplay scene and its stages to their initial states.

        Args:
            return_to (SceneName | None, optional): Scene to return to later,
                if applicable. Defaults to None.
        """
        n = len(self.app.settings.levels)

        self.score = 0
        self.lives = self.app.settings.lives

        self.is_no_miss = True
        self.is_extra_stage = False

        self.stages = [Stage(self, level=i) for i in range(n)]
        self.stage_index = 0
        self.stage = self.stages[self.stage_index]
