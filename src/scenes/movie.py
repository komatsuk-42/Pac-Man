from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..constant import Color, DEFAULT_COLOR, FPS, SceneName
from .model import Scene
if TYPE_CHECKING:
    from ..app import App


class MovieScene(Scene):
    """Represents the inter-stage animation scene.

    This scene displays an animation of Pac-Man and a ghost between stages.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.MOVIE
    pacman_anim_pattern = [0, 1, 1, 2, 2, 1, 1]
    ghost_anim_pattern = [1, 2]
    ghost_color_pattern = [
        Color.RED, Color.PINK, Color.LIGHT_BLUE, Color.ORANGE
    ]

    def __init__(self, app: App) -> None:
        """Initializes the MovieScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

        self._ghost_color_index = 2
        self._anim_index: int
        self._pacman_x: int
        self._ghost_x: int
        self._pacman_speed: int
        self._ghost_speed: int
        self._is_music_started: bool

        self.reset()

    def update(self) -> None:
        """Updates the animation and handles its completion."""
        if not self._is_music_started:
            if self.app.is_sound_on:
                pyxel.playm(2)
            self._is_music_started = True

        self._anim_index += 1

        if self._anim_index == 6 * FPS:
            self._to_counter_movie()

        if self._anim_index >= 12 * FPS:
            pyxel.stop()
            self.app.change_scene(SceneName.PLAY)
            return

        self._pacman_x += self._pacman_speed
        self._ghost_x += self._ghost_speed

    def _to_counter_movie(self) -> None:
        """Changes the animation to its counter-scene sequence."""
        self._pacman_x = -420
        self._ghost_x = -100
        self._pacman_speed = 6
        self._ghost_speed = 4

    def draw(self) -> None:
        """Draws the current frame of the inter-stage animation."""
        if self._anim_index < 6 * FPS:
            self._draw_normal_pacman()
            self._draw_normal_ghost()
        else:
            self._draw_super_pacman()
            self._draw_frightened_ghost()

    def _draw_normal_pacman(self) -> None:
        """Draws Pac-Man in its normal state."""
        u = 16 * self.__class__.pacman_anim_pattern[self._anim_index % 7]
        pyxel.blt(
            self._pacman_x, 187, 0, u, 0, 16, 16,
            Color.BLACK.value, rotate=180, scale=2
        )

    def _draw_normal_ghost(self) -> None:
        """Draws the ghost in its normal state."""
        u = 16 * self.__class__.ghost_anim_pattern[self._anim_index // 2 % 2]
        color = self.__class__.ghost_color_pattern[self._ghost_color_index]

        pyxel.pal(DEFAULT_COLOR, color.value)
        pyxel.blt(
            self._ghost_x, 187, 0, 0, 16, 16, 16, Color.BLACK.value, scale=2
        )
        pyxel.blt(
            self._ghost_x, 187, 0, u, 16, 16, 16, Color.BLACK.value, scale=2
        )
        pyxel.blt(
            self._ghost_x, 187, 0, 48, 32, 16, 16, Color.BLACK.value, scale=2
        )
        pyxel.pal()

    def _draw_super_pacman(self) -> None:
        """Draws Pac-Man in its enlarged state."""
        u = 16 * self.__class__.pacman_anim_pattern[self._anim_index % 7]
        pyxel.blt(
            self._pacman_x, 179, 0, u, 0, 16, 16,
            Color.BLACK.value, scale=4
        )

    def _draw_frightened_ghost(self) -> None:
        """Draws the ghost in its frightened state."""
        u = 16 * self.__class__.ghost_anim_pattern[self._anim_index // 4 % 2]

        pyxel.pal(DEFAULT_COLOR, Color.BLUE.value)
        pyxel.blt(
            self._ghost_x, 187, 0, 0, 16, 16, 16, Color.BLACK.value, scale=2
        )
        pyxel.blt(
            self._ghost_x, 187, 0, u, 16, 16, 16, Color.BLACK.value, scale=2
        )
        pyxel.pal()

        pyxel.blt(
            self._ghost_x, 187, 0, 0, 48, 16, 16, Color.BLACK.value, scale=2
        )

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the animation state and advances the ghost color."""
        le = len(self.__class__.ghost_color_pattern)
        self._ghost_color_index = (self._ghost_color_index + 1) % le
        self._anim_index = 0
        self._pacman_x = 550
        self._ghost_x = 725
        self._pacman_speed = -4
        self._ghost_speed = -5
        self._is_music_started = False
