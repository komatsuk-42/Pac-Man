"""Maze generation, navigation, collectible placement, and map rendering."""

from __future__ import annotations
from typing import TYPE_CHECKING
from collections import deque

import pyxel
from mazegenerator import MazeGenerator

from ..constant import Color, Direction, DIRECTION_TO_OFFSET, CharacterName
if TYPE_CHECKING:
    from .stage import Stage

TILE_SIZE = 16
DRAW_OFFSET = 1  # キャラクター描写時にグリッドの左上から1ピクセルずらす
COLOR_WALL_OUTER = Color.BLUE
COLOR_WALL_INNER = Color.LIGHT_BLUE


class Map:
    """Represent and manage the maze for a game stage.

    The map stores maze walls, Pac-Gums, Super Pac-Gums, coordinate
    conversions, and pathfinding data used by the player and enemies.

    Args:
        stage: The stage that owns this map.
    """

    def __init__(self, stage: Stage) -> None:
        """Initialize the maze and place its collectibles.

        Args:
            stage: The stage that owns this map.
        """
        self.stage = stage

        self._width = self.stage.configs.width
        self._height = self.stage.configs.height
        self._offset_x = (pyxel.width - (self.width * TILE_SIZE)) // 2
        self._offset_y = (pyxel.height - (self.height * TILE_SIZE)) // 2

        size = (self.width, self.height)
        pacgum = self.stage.configs.pacgum
        seed = self.stage.configs.seed

        self._maze: list[list[int]] = MazeGenerator(size=size, seed=seed).maze

        self.n_pacgum = min(pacgum, self._get_max_pacgum())
        self._super_pacgums = self._place_super_pacgums()
        self._pacgums = self._place_pacgums()

        self.wall_timer = 0
        self._super_timer = 0

        is_extra = self.stage.playscene.is_extra_stage
        self._dist_maps = (self._create_dist_maps() if is_extra else None)

    @property
    def width(self) -> int:
        """Return the maze width in tiles."""
        return self._width

    @property
    def height(self) -> int:
        """Return the maze height in tiles."""
        return self._height

    def _place_pacgums(self) -> set[tuple[int, int]]:
        """Place regular Pac-Gums on passable, unoccupied tiles.

        Returns:
            The tile coordinates containing regular Pac-Gums.
        """
        pacgums: set[tuple[int, int]] = set()

        while len(pacgums) < self.n_pacgum - 4:
            x = pyxel.rndi(0, self._width - 1)
            y = pyxel.rndi(0, self._height - 1)
            if (x, y) in pacgums or (x, y) in self._super_pacgums:
                continue
            if self._maze[y][x] == 15:
                continue
            pacgums.add((x, y))

        return pacgums

    def _get_max_pacgum(self) -> int:
        """Count the maximum number of Pac-Gums allowed by the maze.

        Returns:
            The number of passable tiles in the maze.
        """
        max_n = 0
        for y in range(self.height):
            for x in range(self.width):
                if self._maze[y][x] != 15:
                    max_n += 1
        return max_n

    def _place_super_pacgums(self) -> set[tuple[int, int]]:
        """Return the four corner positions for Super Pac-Gums.

        Returns:
            The tile coordinates reserved for Super Pac-Gums.
        """
        max_x, max_y = self._width - 1, self._height - 1
        return {(0, 0), (0, max_y), (max_x, 0), (max_x, max_y)}

    def reset_super_timer(self) -> None:
        """Reset the animation timer for Super Pac-Gums."""
        self._super_timer = 0

    def start_flash(self, t: int) -> None:
        """Start the flashing wall animation for a specified duration.

        Args:
            t: Number of frames for which the wall flash remains active.
        """
        self.wall_timer = t

    def remove_pacgum(self, gx: int, gy: int) -> bool:
        """Remove a regular Pac-Gum from the specified tile.

        Args:
            gx: Horizontal tile coordinate.
            gy: Vertical tile coordinate.

        Returns:
            True if a Pac-Gum was removed, otherwise False.
        """
        if (gx, gy) not in self._pacgums:
            return False

        self._pacgums.remove((gx, gy))
        self.n_pacgum -= 1
        return True

    def remove_super_pacgum(self, gx: int, gy: int) -> bool:
        """Remove a Super Pac-Gum from the specified tile.

        Args:
            gx: Horizontal tile coordinate.
            gy: Vertical tile coordinate.

        Returns:
            True if a Super Pac-Gum was removed, otherwise False.
        """
        if (gx, gy) not in self._super_pacgums:
            return False

        self._super_pacgums.remove((gx, gy))
        self.n_pacgum -= 1
        return True

    def update(self) -> None:
        """Advance map animation timers by one frame."""
        if self.wall_timer > 0:
            self.wall_timer -= 1
        self._super_timer = (self._super_timer + 1) % 256

    def draw(self) -> None:
        """Draw maze walls and all remaining Pac-Gums."""
        outer, inner = COLOR_WALL_OUTER, COLOR_WALL_INNER
        if self.wall_timer > 0:
            if self.wall_timer // 3 % 2:
                outer, inner = Color.WHITE, Color.WHITE

        for y in range(self.height):
            for x in range(self.width):
                cell = self._maze[y][x]
                px = (x * TILE_SIZE) + self._offset_x
                py = (y * TILE_SIZE) + self._offset_y

                if cell & 1:
                    self._draw_wall(
                        px, py, px + TILE_SIZE, py,
                        outer, inner, False
                    )
                if cell & 2:
                    self._draw_wall(
                        px + TILE_SIZE, py, px + TILE_SIZE, py + TILE_SIZE,
                        outer, inner, True
                    )
                if cell & 4:
                    self._draw_wall(
                        px, py + TILE_SIZE, px + TILE_SIZE, py + TILE_SIZE,
                        outer, inner, False
                    )
                if cell & 8:
                    self._draw_wall(
                        px, py, px, py + TILE_SIZE,
                        outer, inner, True
                    )

                if cell == 15:
                    self._draw_42(px, py)

        self._draw_pacgum()
        self._draw_super_pacgums()

    def _draw_wall(
            self, x1: float, y1: float, x2: float, y2: float,
            outer: Color, inner: Color, vertical: bool,
    ) -> None:
        """Draw a wall segment with an outer and inner highlight color.

        Args:
            x1: Horizontal coordinate of the segment's first endpoint.
            y1: Vertical coordinate of the segment's first endpoint.
            x2: Horizontal coordinate of the segment's second endpoint.
            y2: Vertical coordinate of the segment's second endpoint.
            outer: Color used for the outer wall lines.
            inner: Color used for the inner wall line.
            vertical: Whether the segment is vertical.
        """
        if vertical:
            pyxel.line(x1, y1, x2, y2, outer.value)
            pyxel.line(x1 + 1, y1, x2 + 1, y2, inner.value)
            pyxel.line(x1 + 2, y1, x2 + 2, y2, outer.value)
        else:
            pyxel.line(x1, y1, x2, y2, outer.value)
            pyxel.line(x1, y1 + 1, x2, y2 + 1, inner.value)
            pyxel.line(x1, y1 + 2, x2, y2 + 2, outer.value)

    def _draw_42(self, px: int, py: int) -> None:
        """Draw the special marker for a fully enclosed maze tile.

        Args:
            px: Horizontal pixel coordinate of the tile.
            py: Vertical pixel coordinate of the tile.
        """
        size = TILE_SIZE - 3
        pyxel.rect(px + 3, py + 3, size, size, Color.LIGHT_BLUE.value)

    def _draw_pacgum(self) -> None:
        """Draw all regular Pac-Gums remaining on the map."""
        for gx, gy in self._pacgums:
            px, py = self.grid_to_pixel(gx, gy)
            pyxel.blt(px, py, 0, 0, 64, 16, 16, Color.BLACK.value)

    def _draw_super_pacgums(self) -> None:
        """Draw all remaining Super Pac-Gums with blinking animation."""
        for gx, gy in self._super_pacgums:
            px, py = self.grid_to_pixel(gx, gy)

            if self._super_timer // 5 % 2 == 0:
                pyxel.blt(px, py, 0, 16, 64, 16, 16, Color.BLACK.value)

    def is_passable(
            self, gx: int, gy: int, direction: Direction | None
    ) -> bool:
        """Check whether movement is possible from a tile in one direction.

        Args:
            gx: Horizontal tile coordinate.
            gy: Vertical tile coordinate.
            direction: Direction in which movement would occur.

        Returns:
            True if the requested direction is passable, otherwise False.
        """
        if direction is None:
            return False
        return (self._maze[gy][gx] & direction.value == 0)

    def get_initial_position(self, name: CharacterName) -> tuple[int, int]:
        """Return the initial tile position for a character.

        Args:
            name: Character whose starting position is requested.

        Returns:
            The character's initial ``(x, y)`` tile coordinates.
        """
        match name:
            case CharacterName.PACMAN:
                return ((self.width - 1) // 2, (self.height - 1) // 2)
            case CharacterName.AKABEI:
                return (self.width - 1, 1)
            case CharacterName.PINKY:
                return (1, 0)
            case CharacterName.AOSUKE:
                return (self.width - 1 - 1, self.height - 1)
            case CharacterName.GUZUTA:
                return (0, self.height - 1 - 1)

    def grid_to_pixel(self, gx: int, gy: int) -> tuple[float, float]:
        """Convert tile coordinates to pixel coordinates.

        Args:
            gx: Horizontal tile coordinate.
            gy: Vertical tile coordinate.

        Returns:
            The corresponding pixel coordinates with the drawing offset.
        """
        px = (gx * TILE_SIZE) + self._offset_x + DRAW_OFFSET
        py = (gy * TILE_SIZE) + self._offset_y + DRAW_OFFSET
        return (float(px), float(py))

    def is_grid_aligned(self, gx: int, gy: int, px: float, py: float) -> bool:
        """Check whether a pixel position is aligned with a maze tile.

        Args:
            gx: Horizontal tile coordinate.
            gy: Vertical tile coordinate.
            px: Horizontal pixel coordinate.
            py: Vertical pixel coordinate.

        Returns:
            True if the pixel position matches the tile's pixel position.
        """
        x, y = self.grid_to_pixel(gx, gy)
        return (x == px) and (y == py)

    def get_route(self, x1: int, y1: int, x2: int, y2: int) -> list[Direction]:
        """Find the shortest route between two tiles using breadth-first
        search.

        Args:
            x1: Horizontal coordinate of the starting tile.
            y1: Vertical coordinate of the starting tile.
            x2: Horizontal coordinate of the destination tile.
            y2: Vertical coordinate of the destination tile.

        Returns:
            A list of directions from the start tile to the destination tile.
        """
        came_from: dict[tuple[int, int], Direction | None] = {}
        queue: deque[tuple[int, int]] = deque()

        start, end = (x1, y1), (x2, y2)
        came_from[start] = None
        queue.append(start)

        while end not in came_from:
            current = queue.popleft()
            x, y = current

            for dir in Direction:
                dx, dy = DIRECTION_TO_OFFSET[dir]
                new = (x + dx, y + dy)
                if (self._maze[y][x] & dir.value) or (new in came_from):
                    continue
                came_from[new] = dir
                queue.append(new)

        route = []
        xy = end
        while (d := came_from[xy]) is not None:
            route.append(d)
            dx, dy = DIRECTION_TO_OFFSET[d]
            x, y = xy
            xy = (x - dx, y - dy)

        return route[::-1]

    # ExtraStage用

    def _create_dist_maps(self) -> dict[tuple[int, int], list[list[int]]]:
        """Create distance maps for every passable tile.

        Returns:
            A mapping from each source tile to its distance grid.
        """
        _dist_maps = {}

        for y in range(self.height):
            for x in range(self.width):
                if self._maze[y][x] == 15:
                    continue
                _dist_maps[(x, y)] = self._dijkstra(x, y)

        return _dist_maps

    def _dijkstra(self, x: int, y: int) -> list[list[int]]:
        """Calculate distances from one tile to every reachable tile.

        Args:
            x: Horizontal coordinate of the source tile.
            y: Vertical coordinate of the source tile.

        Returns:
            A grid containing the shortest distance from the source tile.
        """
        dists = [[-1] * self.width for _ in range(self.height)]
        queue: deque[tuple[int, int]] = deque()

        dists[y][x] = 0
        queue.append((x, y))

        while queue:
            current = queue.popleft()
            x, y = current

            for dir in Direction:
                dx, dy = DIRECTION_TO_OFFSET[dir]
                nx, ny = x + dx, y + dy
                if (self._maze[y][x] & dir.value) or (dists[ny][nx] != -1):
                    continue
                dists[ny][nx] = dists[y][x] + 1
                queue.append((nx, ny))

        return dists

    def get_dist(self, x1: int, y1: int, x2: int, y2: int) -> int:
        """Return the shortest distance between two tiles.

        Args:
            x1: Horizontal coordinate of the first tile.
            y1: Vertical coordinate of the first tile.
            x2: Horizontal coordinate of the second tile.
            y2: Vertical coordinate of the second tile.

        Returns:
            The shortest path distance between the two tiles.
        """
        assert self._dist_maps is not None
        return self._dist_maps[(x2, y2)][y1][x1]
