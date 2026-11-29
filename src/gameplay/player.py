"""Player movement, input handling, animation, and rendering."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..constant import (
    Color,
    Direction, DIRECTION_TO_OFFSET, MAX_SPEED,
    CharacterName, MISS_ANIM_INTERVAL
)
from ..util import InputDetector
from .map import Map
if TYPE_CHECKING:
    from .stage import Stage


class Player:
    """Represent the player character during a game stage.

    The player handles directional input, movement between maze tiles,
    temporary power-up speed, and the miss animation.

    Args:
        stage: The stage that owns the player.
        map: The map on which the player moves.
    """

    name = CharacterName.PACMAN
    color = Color.YELLOW
    anim_pattern = [0, 1, 2, 1]

    def __init__(self, stage: Stage, map: Map) -> None:
        """Initialize the player at its starting position.

        Args:
            stage: The stage that owns the player.
            map: The map on which the player moves.
        """
        self.stage = stage
        self.map = map

        self.gx, self.gy = self.map.get_initial_position(self.__class__.name)
        self.px, self.py = self.map.grid_to_pixel(self.gx, self.gy)
        self.current_dir: Direction | None = None
        self._reserved_dir: Direction | None = None

        self._speed_rate = 0.25
        self._anim_index = 0

        self._is_miss = False
        self.miss_timer = 0

    def become_super(self) -> None:
        """Increase the player's movement speed during Super mode."""
        self._speed_rate = 0.3

    def end_super(self) -> None:
        """Restore the player's normal movement speed."""
        self._speed_rate = 0.25

    def start_miss_anim(self) -> None:
        """Start the animation shown when the player misses."""
        self._is_miss = True

    def update(self) -> None:
        """Process input and advance the player's position by one frame."""
        # ミスアニメ
        if self._is_miss:
            self.miss_timer += 1
            return

        # 予約入力、同一方向が入力された場合無効
        if InputDetector.is_pressed(InputDetector.UP):
            self._set_reserved_dir(Direction.UP)
        if InputDetector.is_pressed(InputDetector.DOWN):
            self._set_reserved_dir(Direction.DOWN)
        if InputDetector.is_pressed(InputDetector.LEFT):
            self._set_reserved_dir(Direction.LEFT)
        if InputDetector.is_pressed(InputDetector.RIGHT):
            self._set_reserved_dir(Direction.RIGHT)

        # 次の移動で曲がり角に到達し、予約済みの場合、今回で到達済みとみなす
        if self._can_change_direction():
            self.current_dir = self._reserved_dir
            self._reserved_dir = None

        # 座標更新
        if self.map.is_passable(self.gx, self.gy, self.current_dir):
            self._update_coordinate()

            # アニメーション更新
            self._anim_index = (self._anim_index + 1) % 4

    def _set_reserved_dir(self, dir: Direction) -> None:
        """Store a requested direction for the next available turn.

        Args:
            dir: Direction requested by the player.
        """
        self._reserved_dir = dir if self.current_dir != dir else None

    def _can_change_direction(self) -> bool:
        """Check whether the player can turn into the reserved direction.

        Returns:
            True if the player can turn immediately or on the next tile.
        """
        # 今曲がれる
        if (
            self.map.is_grid_aligned(self.gx, self.gy, self.px, self.py)
            and self.map.is_passable(self.gx, self.gy, self._reserved_dir)
        ):
            return True

        # 仮に座標を進めて、曲がれるか確認
        if self.map.is_passable(self.gx, self.gy, self._reserved_dir):
            gx, gy, px, py = self.gx, self.gy, self.px, self.py
            self._update_coordinate()

            if (
                self.map.is_grid_aligned(self.gx, self.gy, self.px, self.py)
                and self.map.is_passable(self.gx, self.gy, self._reserved_dir)
            ):
                return True

            self.gx, self.gy, self.px, self.py = gx, gy, px, py

        return False

    def _update_coordinate(self) -> None:
        """Advance the player position according to speed and direction."""
        assert self.current_dir is not None
        dx, dy = DIRECTION_TO_OFFSET[self.current_dir]
        speed_rate = self._speed_rate * self.stage.playscene.app.player_speed

        self.px += MAX_SPEED * speed_rate * dx
        self.py += MAX_SPEED * speed_rate * dy

        next = self.map.grid_to_pixel(self.gx + dx, self.gy + dy)
        current = self.map.grid_to_pixel(self.gx, self.gy)
        pixel = (self.px, self.py)

        if (pixel >= next >= current) or (pixel <= next <= current):
            self.px, self.py = next
            self.gx += dx
            self.gy += dy

    def draw(self) -> None:
        """Draw the player or the miss animation on the screen."""
        if self._is_miss:
            u = 16 * (self.miss_timer // MISS_ANIM_INTERVAL)
            pyxel.blt(
                self.px, self.py, 0,
                u, 80, 16, 16, Color.BLACK.value,
            )
            return

        u = 16 * self.__class__.anim_pattern[self._anim_index]
        rot = {
            Direction.UP: 270, Direction.DOWN: 90,
            Direction.LEFT: 180, Direction.RIGHT: 0,
        }[self.current_dir] if self.current_dir else 0

        pyxel.blt(
            self.px, self.py, 0,
            u, 0, 16, 16, Color.BLACK.value, rotate=rot
        )
