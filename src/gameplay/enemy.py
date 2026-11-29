"""Enemy character implementations and their chase behaviors."""

from __future__ import annotations
from typing import TYPE_CHECKING
from random import choice

import pyxel

from ..constant import Color, DIRECTION_TO_OFFSET, CharacterName
from .enemy_model import Enemy
from .map import Map
from .player import Player
if TYPE_CHECKING:
    from .stage import Stage


class Akabei(Enemy):
    """Akabei directly targets the player's tile."""

    name = CharacterName.AKABEI
    _color = Color.RED

    def _get_chase_target(self) -> tuple[int, int]:
        return (self.player.gx, self.player.gy)


class Pinky(Enemy):
    """Pinky targets tiles ahead of the player."""

    name = CharacterName.PINKY
    _color = Color.PINK

    def _get_chase_target(self) -> tuple[int, int]:
        dx, dy = (
            DIRECTION_TO_OFFSET[self.player.current_dir]
            if self.player.current_dir else (0, 0)
        )
        return (self.player.gx + 4 * dx, self.player.gy + 4 * dy)


class Aosuke(Enemy):
    """Aosuke targets a tile based on the player and Akabei positions."""

    name = CharacterName.AOSUKE
    _color = Color.LIGHT_BLUE

    def __init__(
            self, stage: Stage, map: Map, player: Player, akabei: Akabei
    ) -> None:
        """Initialize Aosuke with a reference to Akabei.

        Args:
            stage: The stage that owns Aosuke.
            map: The map on which Aosuke moves.
            player: The player targeted by Aosuke.
            akabei: The Akabei instance used to calculate the target.
        """
        self.akabei = akabei
        super().__init__(stage, map, player)

    def _get_chase_target(self) -> tuple[int, int]:
        """Calculate Aosuke's chase target.

        Returns:
            The target tile coordinates.
        """
        dx, dy = (
            DIRECTION_TO_OFFSET[self.player.current_dir]
            if self.player.current_dir else (0, 0)
        )
        plx, ply = self.player.gx + 2 * dx, self.player.gy + 2 * dy
        return (plx * 2 - self.akabei.gx, ply * 2 - self.akabei.gy)


class Guzuta(Enemy):
    """Guzuta retreats when it gets close to the player."""

    name = CharacterName.GUZUTA
    _color = Color.ORANGE

    def _get_chase_target(self) -> tuple[int, int]:
        """Return a target based on the distance to the player.

        Returns:
            The target tile coordinates.
        """
        dist = self._euclidean_dist(
            self.gx, self.player.gx, self.gy, self.player.gy
        )

        if dist < 64:
            return self.map.get_initial_position(self.__class__.name)
        return (self.player.gx, self.player.gy)


class AkabeiExtra(Akabei):
    """AkabeiExtra uses distance-map pathfinding."""

    _default_speed = 0.3

    def _get_chase_target(self) -> tuple[int, int]:
        """Choose the next pathfinding tile toward the player.

        Returns:
            The next target tile coordinates.
        """
        x2, y2 = self.player.gx, self.player.gy
        return self._get_dijkstra_next_pos(x2, y2)


class PinkyExtra(Pinky):
    """PinkyExtra uses pathfinding toward a forward target."""

    def _get_chase_target(self) -> tuple[int, int]:
        """Choose a pathfinding target ahead of the player.

        Returns:
            The next target tile coordinates.
        """
        if not self.player.current_dir:
            x2, y2 = self.player.gx, self.player.gy

        else:
            dx, dy = DIRECTION_TO_OFFSET[self.player.current_dir]
            x2, y2 = self.player.gx, self.player.gy

            while self.map.is_passable(x2, y2, self.player.current_dir):
                x2, y2 = x2 + dx, y2 + dy
                if abs(x2 - self.player.gx + y2 - self.player.gy) == 4:
                    break

        return self._get_dijkstra_next_pos(x2, y2)


class AosukeExtra(Aosuke):
    """AosukeExtra uses a rotated vector targeting strategy."""

    def _get_chase_target(self) -> tuple[int, int]:
        """Calculate the rotated target based on Akabei's position.

        Returns:
            The target tile coordinates.
        """
        dx, dy = (
            DIRECTION_TO_OFFSET[self.player.current_dir]
            if self.player.current_dir else (0, 0)
        )

        plx, ply = self.player.gx + 2 * dx, self.player.gy + 2 * dy
        vx, vy = plx - self.akabei.gx, ply - self.akabei.gy

        return (plx - vy, ply + vx)


class GuzutaExtra(Guzuta):
    """GuzutaExtra uses randomized pathfinding behavior."""

    def _get_chase_target(self) -> tuple[int, int]:
        """Select one of several randomized chase strategies.

        Returns:
            The selected target tile coordinates.
        """
        plx, ply = self.player.gx, self.player.gy

        match pyxel.rndi(0, 2):
            case 0:
                return (plx, ply)

            case 1:
                return self._get_dijkstra_next_pos(plx, ply)

            case _:
                dir = choice(self._get_candidates())
                dx, dy = DIRECTION_TO_OFFSET[dir]
                return (self.gx + dx, self.gy + dy)
