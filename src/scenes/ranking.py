"""Ranking scene for the game's high score table."""

from __future__ import annotations
from typing import TYPE_CHECKING
import json
import os
import logging

import pyxel

from ..util import InputDetector
from ..constant import BASE_DIR, Color, SceneName
from .model import Scene
if TYPE_CHECKING:
    from ..app import App

MAX_RANKING_ENTRIES = 10
ENTRIES_PER_PAGE = 5
MAX_PAGES = 2

logger = logging.getLogger(__name__)


class RankingScene(Scene):
    """Represents the ranking scene of the game.

    This scene loads and displays the high scores from the configured
    highscore file, supporting pagination if there are many entries.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.RANKING

    def __init__(self, app: App) -> None:
        """Initializes the RankingScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._highscore_filename = str(
            BASE_DIR / self.app.settings.highscore_filename
        )
        self._ranking_data: list[dict[str, str | int]]
        self._page: int

        self.reset()

    def load_ranking(self) -> None:
        """Loads the ranking data from the highscore JSON file.

        Parses the highscore file specified in the application settings, sorts
        the entries in descending order by score, and handles any missing or
        corrupted files gracefully by defaulting to an empty ranking list.
        """
        if not os.path.exists(self._highscore_filename):
            self._ranking_data = []
            return

        try:
            with open(self._highscore_filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    self._ranking_data = sorted(
                        data, key=lambda x: x.get("score", 0), reverse=True
                    )
                    logger.info(
                        f"Successfully loaded {len(self._ranking_data)} "
                        f"ranking entries from '{self._highscore_filename}'."
                    )
                else:
                    logger.warning(
                        "Invalid format in highscore file "
                        f"'{self._highscore_filename}': expected a JSON list. "
                        "Resetting ranking data to empty."
                    )
                    self._ranking_data = []
        except json.JSONDecodeError as e:
            logger.error(
                f"Failed to parse highscore file '{self._highscore_filename}'."
                f" The file might be corrupted. Error: {e}"
            )
            self._ranking_data = []
        except PermissionError as e:
            logger.error(
                "Permission denied when trying to read highscore file "
                f"'{self._highscore_filename}'. Error: {e}"
            )
            self._ranking_data = []
        except Exception as e:
            logger.error(
                "An unexpected error occurred while reading highscore file "
                f"'{self._highscore_filename}'. Error: {e}"
            )
            self._ranking_data = []

    def update(self) -> None:
        """Updates the ranking scene's state once per frame.

        Handles user inputs for returning to the main menu and navigating
        through pages of ranking entries.
        """
        if pyxel.btnp(pyxel.KEY_Q):
            self.app.change_scene(SceneName.TITLE)

        if len(self._ranking_data) > ENTRIES_PER_PAGE:
            if (
                InputDetector.is_just_pressed(InputDetector.LEFT)
                or InputDetector.is_just_pressed(InputDetector.RIGHT)
            ):
                self._page = 1 - self._page
        else:
            self._page = 0

    def draw(self) -> None:
        """Draws the ranking scene elements to the screen.

        Displays the current page of ranking entries (names and scores),
        handles empty records, and shows pagination and navigation controls.
        """
        self.draw_text_center_x(19, "RANKING", Color.YELLOW.value, size=22)

        if not self._ranking_data:
            self.draw_text_center_x(
                175, "NO RECORD YET", Color.LIGHT_BLUE.value, size=22
            )
        else:
            start_idx = self._page * ENTRIES_PER_PAGE
            entries = self._ranking_data[
                start_idx:start_idx + ENTRIES_PER_PAGE
            ]

            start_y = 88
            line_height = 38
            for i, entry in enumerate(entries):
                rank = start_idx + i + 1
                y = start_y + (i * line_height)
                name = entry.get("name", "ANON")
                score = entry.get("score", 0)

                text = f"{rank:2d}.{name:<10} {score:7d}"
                self.draw_text_center_x(y, text, Color.WHITE.value, 19)

            if len(self._ranking_data) > ENTRIES_PER_PAGE:
                page_text = (
                    "< PAGE 1/2 >" if self._page == 0 else "< PAGE 2/2 >"
                )
                self.draw_text_center_x(
                    300, page_text, Color.LIGHT_BLUE.value, 19
                )

        self.draw_text_center_x(338, "[Q]: MAIN MENU", Color.PINK.value, 19)

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the ranking scene to its initial state.

        Args:
            return_to (SceneName | None, optional): Scene to return to later,
                if applicable. Defaults to None.
        """
        self._page = 0
        self.load_ranking()
