"""Base enemy behavior, movement, targeting, and rendering."""

from __future__ import annotations
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
from random import choice

import pyxel

from ..constant import (
    Color, DEFAULT_COLOR, FPS,
    Direction, DIRECTION_TO_OFFSET, MAX_SPEED,
    EnemyState, CharacterName,
)
from .map import Map
from .player import Player
if TYPE_CHECKING:
    from .stage import Stage

DIRECTION_TO_OPPOSITE = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.RIGHT: Direction.LEFT,
    Direction.LEFT: Direction.RIGHT,
}


class Enemy(ABC):
    """Provide common behavior for all enemy characters.

    This base class manages enemy movement, state transitions, targeting,
    collision behavior, and rendering. Subclasses provide chase targets.

    Args:
        stage: The stage that owns the enemy.
        map: The map on which the enemy moves.
        player: The player targeted by the enemy.
    """

    name: CharacterName
    _color: Color
    _default_speed: float = 0.25
    _anim_pattern = [1, 2]

    def __init__(self, stage: Stage, map: Map, player: Player) -> None:
        """Initialize an enemy at its character-specific starting position.

        Args:
            stage: The stage that owns the enemy.
            map: The map on which the enemy moves.
            player: The player targeted by the enemy.
        """
        self.stage = stage
        self.map = map
        self.player = player

        self.gx, self.gy = self.map.get_initial_position(self.__class__.name)
        self.px, self.py = self.map.grid_to_pixel(self.gx, self.gy)
        self._target_x: int | None = None
        self._target_y: int | None = None
        self._current_dir: Direction | None = None

        self._speed_rate = self.__class__._default_speed
        self._anim_index = 0

        self.state: EnemyState = EnemyState.NORMAL
        self._waiting_timer = 0
        self._flash_timer = 0
        self._homing_route: list[Direction] | None = None

    def prepare_start(self) -> None:
        """Set the initial target and movement direction."""
        self._target_x, self._target_y = self._get_target()
        self._current_dir = self._choose_direction()

    def has_hitbox(self) -> bool:
        """Check whether the enemy can currently collide with the player.

        Returns:
            True if the enemy has an active collision hitbox.
        """
        is_invincible = self.stage.playscene.app.is_invincible
        if is_invincible and self.state == EnemyState.NORMAL:
            return False

        if self.state in (EnemyState.NORMAL, EnemyState.FRIGHTENING):
            return True
        return False

    def become_frightening(self) -> None:
        """Put the enemy into the frightened state."""
        if self.state == EnemyState.FRIGHTENING:
            self._flash_timer = 0

        if self.state == EnemyState.NORMAL:
            self.state = EnemyState.FRIGHTENING
            self._speed_rate = self.__class__._default_speed / 2
            self.reverse_dir()

    def prepare_end_frightening(self, t: int) -> None:
        """Start the flashing warning before frightened mode ends.

        Args:
            t: Number of frames remaining in frightened mode.
        """
        if self.state == EnemyState.FRIGHTENING:
            self._flash_timer = t

    def end_frightening(self) -> None:
        """Return the enemy from frightened mode to normal mode."""
        if self.state == EnemyState.FRIGHTENING:
            self.state = EnemyState.NORMAL
            self._speed_rate = self.__class__._default_speed

    def become_bitten(self) -> None:
        """Mark the enemy as bitten and prepare it to return home."""
        self.state = EnemyState.BITTEN

    def reverse_dir(self) -> None:
        """Reverse the enemy's current movement direction."""
        assert self._current_dir is not None
        dx, dy = DIRECTION_TO_OFFSET[self._current_dir]

        # グリッド間を移動中の場合
        if not self.map.is_grid_aligned(self.gx, self.gy, self.px, self.py):
            self.gx, self.gy = self.gx + dx, self.gy + dy

        self._current_dir = DIRECTION_TO_OPPOSITE[self._current_dir]

    def update(self) -> None:
        """Advance the enemy state, animation, and position by one frame."""
        self._tick_waiting_timer()
        if self._waiting_timer > 0:
            return

        if self.state == EnemyState.BITTEN:
            self._become_only_eye()

        if self.state == EnemyState.ONLY_EYE:
            self._update_only_eye()

        if self.state == EnemyState.FRIGHTENING and self._flash_timer > 0:
            self._flash_timer -= 1

        if self.state in (
            EnemyState.NORMAL, EnemyState.FRIGHTENING, EnemyState.WAITING
        ):
            if self.map.is_grid_aligned(self.gx, self.gy, self.px, self.py):
                self._target_x, self._target_y = self._get_target()
                self._current_dir = self._choose_direction()
            self._anim_index = (self._anim_index + 1) % 256

        self._update_coordinate()

    def _tick_waiting_timer(self) -> None:
        """Advance the waiting timer and restore normal movement when done."""
        if self._waiting_timer > 0:
            self._waiting_timer -= 1
            if self._waiting_timer == 0:
                self.state = EnemyState.NORMAL

    def _become_only_eye(self) -> None:
        """Change a bitten enemy into its returning-eye state."""
        self.state = EnemyState.ONLY_EYE
        self._speed_rate = 1.0

    def _update_only_eye(self) -> None:
        """Move a returning eye toward its initial position."""
        if self.map.is_grid_aligned(self.gx, self.gy, self.px, self.py):
            self._current_dir = self._get_next_dir()

            if not self._current_dir:
                self.state = EnemyState.WAITING
                self._speed_rate = self.__class__._default_speed
                self._waiting_timer = 2 * FPS
                return

            dx, dy = DIRECTION_TO_OFFSET[self._current_dir]
            self._target_x, self._target_y = self.gx + dx, self.gy + dy

    def _get_next_dir(self) -> Direction | None:
        """Get the next direction on the route back to the enemy's home.

        Returns:
            The next route direction, or None when the enemy has arrived.
        """
        if self._homing_route is None:
            x2, y2 = self.map.get_initial_position(self.__class__.name)
            self._homing_route = self.map.get_route(self.gx, self.gy, x2, y2)

        if len(self._homing_route) == 0:
            self._homing_route = None
            return None

        return self._homing_route.pop(0)

    def _get_target(self) -> tuple[int, int]:
        """Select a target according to the enemy's current state.

        Returns:
            The target tile coordinates.
        """
        if self.state == EnemyState.FRIGHTENING:
            return self._get_frightening_target()
        if self.stage.is_chase_mode:
            return self._get_chase_target()
        else:
            return self._get_scatter_target()

    @abstractmethod
    def _get_chase_target(self) -> tuple[int, int]:
        """Return the target tile used during chase mode."""
        pass

    def _get_scatter_target(self) -> tuple[int, int]:
        """Return the enemy's home tile used during scatter mode.

        Returns:
            The enemy's initial tile coordinates.
        """
        return self.map.get_initial_position(self.__class__.name)

    def _get_frightening_target(self) -> tuple[int, int]:
        """Choose a random passable target while frightened.

        Returns:
            A neighboring tile selected for frightened movement.
        """
        candidates = self._get_candidates()

        if len(candidates) == 1:
            dx, dy = DIRECTION_TO_OFFSET[candidates[0]]
            return (self.gx + dx, self.gy + dy)

        assert self._current_dir is not None
        if (
            (opposite := DIRECTION_TO_OPPOSITE[self._current_dir])
            in candidates
           ):
            candidates.remove(opposite)

        dir = choice(candidates)
        dx, dy = DIRECTION_TO_OFFSET[dir]
        return (self.gx + dx, self.gy + dy)

    def _get_candidates(self) -> list[Direction]:
        """Return all passable directions from the current tile.

        Returns:
            A list of directions that do not cross a wall.
        """
        return [
            dir for dir in Direction
            if self.map.is_passable(self.gx, self.gy, dir)
        ]

    def _get_dijkstra_next_pos(self, x2: int, y2: int) -> tuple[int, int]:
        """Choose the next tile using precomputed path distances.

        Args:
            x2: Horizontal coordinate of the target tile.
            y2: Vertical coordinate of the target tile.

        Returns:
            The next tile that minimizes the distance to the target.
        """
        candidates = self._get_candidates()

        if len(candidates) == 1:
            dx, dy = DIRECTION_TO_OFFSET[candidates[0]]
            return (self.gx + dx, self.gy + dy)

        opposite = (
            DIRECTION_TO_OPPOSITE[self._current_dir]
            if self._current_dir else None
        )
        if opposite in candidates:
            candidates.remove(opposite)

        distances = {}
        for dir in candidates:
            dx, dy = DIRECTION_TO_OFFSET[dir]
            x1, y1 = self.gx + dx, self.gy + dy
            distances[(x1, y1)] = self.map.get_dist(x1, y1, x2, y2)

        return min(distances, key=lambda dir: distances[dir])

    def _choose_direction(self) -> Direction:
        """Choose the passable direction closest to the current target.

        Returns:
            The selected movement direction.
        """
        # ユークリッド距離
        distances = {
            dir: dist
            for dir in Direction
            if (dist := self._distance_after_move(dir)) != -1
        }

        # 行き止まり
        if len(distances) == 1:
            return next(iter(distances))

        # Uターンを禁止
        if self._current_dir:
            distances.pop(DIRECTION_TO_OPPOSITE[self._current_dir], None)

        return min(distances, key=lambda dir: distances[dir])

    def _distance_after_move(self, direction: Direction) -> int:
        """Calculate the squared distance after moving in a direction.

        Args:
            direction: Direction in which the enemy would move.

        Returns:
            The squared distance to the target, or -1 if blocked.
        """
        if not self.map.is_passable(self.gx, self.gy, direction):
            return -1

        dx, dy = DIRECTION_TO_OFFSET[direction]
        assert (self._target_x is not None) and (self._target_y is not None)
        return self._euclidean_dist(
            self.gx + dx, self._target_x, self.gy + dy, self._target_y
        )

    def _euclidean_dist(self, x1: int, x2: int, y1: int, y2: int) -> int:
        """Calculate the squared Euclidean distance between two coordinates.

        Args:
            x1: Horizontal coordinate of the first point.
            x2: Horizontal coordinate of the second point.
            y1: Vertical coordinate of the first point.
            y2: Vertical coordinate of the second point.

        Returns:
            The squared Euclidean distance.
        """
        return (x1 - x2) ** 2 + (y1 - y2) ** 2

    def _update_coordinate(self) -> None:
        """Advance the enemy position according to its speed and direction."""
        if self.stage.playscene.app.is_ghost_freeze:
            return

        assert self._current_dir is not None
        dx, dy = DIRECTION_TO_OFFSET[self._current_dir]
        self.px += MAX_SPEED * self._speed_rate * dx
        self.py += MAX_SPEED * self._speed_rate * dy

        next = self.map.grid_to_pixel(self.gx + dx, self.gy + dy)
        current = self.map.grid_to_pixel(self.gx, self.gy)
        pixel = (self.px, self.py)

        if (pixel >= next >= current) or (pixel <= next <= current):
            self.px, self.py = next
            self.gx += dx
            self.gy += dy

    def draw(self) -> None:
        """Draw the enemy according to its current state."""
        match self.state:
            case EnemyState.NORMAL:
                self._draw_body()
                self._draw_eye()

            case EnemyState.FRIGHTENING:
                self._draw_frightening()

            case EnemyState.BITTEN:
                pass

            case EnemyState.ONLY_EYE:
                self._draw_eye()

            case EnemyState.WAITING:
                self._draw_waiting()

    def _draw_body(self, color: Color | None = None) -> None:
        """Draw the enemy's animated body.

        Args:
            color: Optional temporary body color for flashing effects.
        """
        if not color:
            color = self.__class__._color
        u = 16 * self.__class__._anim_pattern[self._anim_index % 2]

        pyxel.pal(DEFAULT_COLOR, color.value)
        pyxel.blt(self.px, self.py, 0, 0, 16, 16, 16, Color.BLACK.value)
        pyxel.blt(self.px, self.py, 0, u, 16, 16, 16, Color.BLACK.value)
        pyxel.pal()

    def _draw_eye(self) -> None:
        """Draw the enemy's eyes facing its current direction."""
        assert self._current_dir is not None
        u = 16 * {
            Direction.UP: 0, Direction.DOWN: 1,
            Direction.RIGHT: 2, Direction.LEFT: 3,
        }[self._current_dir]

        pyxel.blt(self.px, self.py, 0, u, 32, 16, 16, Color.BLACK.value)

    def _draw_waiting(self) -> None:
        """Draw an enemy waiting to leave its home area."""
        if self._waiting_timer // 3 % 2:
            self._draw_body()
        else:
            self._draw_body(Color.WHITE)
        self._draw_eye()

    def _draw_frightening(self) -> None:
        """Draw the enemy in frightened mode with optional flashing."""
        if self._flash_timer == 0:
            self._draw_frightening_body()
            self._draw_frightening_eye()

        else:
            if self._flash_timer // 3 % 2:
                self._draw_frightening_body()
                self._draw_frightening_eye()
            else:
                self._draw_frightening_body(Color.WHITE)
                self._draw_frightening_eye(Color.RED)

    def _draw_frightening_body(self, color: Color | None = None) -> None:
        """Draw the frightened enemy body.

        Args:
            color: Optional temporary body color for the warning flash.
        """
        if not color:
            color = Color.BLUE
        u = 16 * self.__class__._anim_pattern[self._anim_index // 2 % 2]

        pyxel.pal(DEFAULT_COLOR, color.value)
        pyxel.blt(self.px, self.py, 0, 0, 16, 16, 16, Color.BLACK.value)
        pyxel.blt(self.px, self.py, 0, u, 16, 16, 16, Color.BLACK.value)
        pyxel.pal()

    def _draw_frightening_eye(self, color: Color | None = None) -> None:
        """Draw the frightened enemy eyes.

        Args:
            color: Optional color applied to the eye sprite.
        """
        if color:
            pyxel.pal(Color.WHITE.value, color.value)
            pyxel.blt(self.px, self.py, 0, 0, 48, 16, 16, Color.BLACK.value)
            pyxel.pal()
        else:
            pyxel.blt(self.px, self.py, 0, 0, 48, 16, 16, Color.BLACK.value)
