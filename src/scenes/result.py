"""Module containing the result scenes for the game (Win/Lose)."""

from __future__ import annotations
from typing import TYPE_CHECKING, cast
import json
import os
import tempfile
import logging

import pyxel

from ..constant import BASE_DIR, Color, SceneName
from ..util import TextField
from .model import Scene
from .play import PlayScene
from .ranking import MAX_RANKING_ENTRIES
if TYPE_CHECKING:
    from ..app import App

logger = logging.getLogger(__name__)


class BaseResultScene(Scene):
    """Base class for result scenes (Win/Lose).

    Handles displaying the final score, allowing the user to input their name,
    and saving the score to the highscore file safely.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name: SceneName

    def __init__(self, app: App) -> None:
        """Initializes the BaseResultScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)
        self._highscore_filename = str(
            BASE_DIR / self.app.settings.highscore_filename
        )
        self._text_field = TextField(max_length=10)
        self._is_saved = False
        self._save_failed = False
        self._is_music_started = False
        self._score = 0

    def reset(self, return_to: SceneName | None = None) -> None:
        """Resets the scene to its initial state.

        Args:
            return_to (SceneName | None, optional): Scene to return to later,
                if applicable. Defaults to None.
        """
        self._text_field.reset()
        self._is_saved = False
        self._save_failed = False
        self._is_music_started = False
        play_scene = cast(PlayScene, self.app.scenes[SceneName.PLAY])
        self._score = play_scene.score

    def _save_score(self) -> bool:
        """Saves the player's score to the highscore file.

        Uses atomic writing with a temporary file to prevent data corruption.

        Returns:
            bool: True if the score was successfully saved, False otherwise.
        """
        data = []
        if os.path.exists(self._highscore_filename):
            try:
                with open(
                    self._highscore_filename, "r", encoding="utf-8"
                ) as f:
                    loaded_data = json.load(f)
                    if isinstance(loaded_data, list):
                        data = loaded_data
            except json.JSONDecodeError as e:
                logger.error(
                    "Failed to parse highscore file "
                    f"'{self._highscore_filename}'. "
                    f"The file might be corrupted. Error: {e}"
                    )
                return False
            except PermissionError as e:
                logger.error(
                    "Permission denied when trying to read "
                    f"highscore file '{self._highscore_filename}'."
                    f"Error: {e}"
                    )
                return False
            except Exception as e:
                logger.error(
                    "An unexpected error occurred while reading "
                    f"highscore file '{self._highscore_filename}'. "
                    f"Error: {e}"
                    )
                return False

        name_to_save = self._text_field.text.strip()

        data.append({"name": name_to_save, "score": self._score})
        data = sorted(
            data, key=lambda x: x.get("score", 0), reverse=True
            )[:MAX_RANKING_ENTRIES]
        target_dir = os.path.dirname(
            os.path.abspath(self._highscore_filename)
            ) or '.'

        try:
            fd, temp_filename = tempfile.mkstemp(
                dir=target_dir,
                suffix=".json.tmp"
            )

        except OSError as e:
            logger.error(
                f"Failed to create temporary file in '{target_dir}'. "
                f"Error: {e}"
                )
            return False

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
                f.flush()
                os.fsync(f.fileno())

            os.replace(temp_filename, self._highscore_filename)
            logger.info("Successfully saved highscore data.")
            return True

        except PermissionError as e:
            logger.error(
                "Permission denied during atomic write. "
                f"Cannot write to '{temp_filename}' or "
                f"replace '{self._highscore_filename}'. Error: {e}"
                )
        except OSError as e:
            logger.error(
                "OS error occurred while writing highscore data. "
                "This might be due to insufficient disk space "
                f"or I/O issues. Error: {e}"
                )
        except Exception as e:
            logger.error(
                "An unexpected error occurred during the "
                "atomic write process for highscore data."
                f"Error: {e}"
                )

        try:
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
                logger.info(
                    f"Cleaned up temporary file '{temp_filename}'"
                    "after a failed save attempt."
                    )
        except Exception as cleanup_error:
            logger.warning(
                "Failed to clean up temporary file "
                f"'{temp_filename}'. It may require "
                f"manual deletion. Error: {cleanup_error}"
                )
        return False

    def update(self) -> None:
        """Updates the scene state once per frame.

        Manages background music playback, text field inputs for the player's
        name, and scene transitions to the title screen after a successful
        save.
        """
        if not self._is_music_started:
            if self.app.is_sound_on:
                pyxel.playm(3, loop=True)
            self._is_music_started = True

        if not self._is_saved:
            self._text_field.update()

            if pyxel.btnp(pyxel.KEY_RETURN):
                if not self._text_field.is_empty():
                    self._save_failed = not self._save_score()
                    self._is_saved = True
        else:
            if pyxel.btnp(pyxel.KEY_RETURN):
                pyxel.stop()
                self.app.change_scene(SceneName.TITLE, reset=True)

    def draw(self) -> None:
        """Draws the scene elements to the screen.

        Displays the score, the text field for name input, and feedback
        messages regarding the save status.
        """
        self.draw_text_center_x(
            75, f"SCORE: {self._score}", Color.LIGHT_BLUE.value, size=22
        )

        if not self._is_saved:
            self.draw_text_center_x(
                144, "TYPE YOUR NAME", Color.PEACH.value, size=15
            )
            self.draw_text_center_x(
                169, "(A-Z, 0-9, SPACE):", Color.PEACH.value, size=15
            )

            cursor_char = "_" if pyxel.frame_count % 30 < 15 else " "
            display_text = self._text_field.get_display_text() + cursor_char
            self.draw_text(50, 206, display_text, Color.WHITE.value, size=22)

            self.draw_text(
                50,
                244,
                (f"LENGTH: {len(self._text_field.text)}"
                 f"/{self._text_field.max_length}"),
                Color.RED.value,
                size=15
            )
            if self._text_field.text.strip():
                self.draw_text_center_x(
                    313,
                    "[ENTER] SAVE  [BS] DELETE",
                    Color.YELLOW.value,
                    size=15
                )
            else:
                self.draw_text_center_x(
                    313,
                    "ENTER AT LEAST 1 CHARACTER",
                    Color.WHITE.value,
                    size=15
                )
        else:
            if self._save_failed:
                self.draw_text_center_x(
                    188, "SAVE FAILED!", Color.RED.value, size=22
                )
            else:
                self.draw_text_center_x(
                    188, "SAVED!", Color.LIGHT_BLUE.value, size=22
                )
            self.draw_text_center_x(
                313, "- PRESS ENTER -", Color.YELLOW.value, size=22
            )


class WinScene(BaseResultScene):
    """Represents the scene displayed when the player wins the game.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.WIN

    def __init__(self, app: App) -> None:
        """Initializes the WinScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

    def draw(self) -> None:
        """Draws the winning message and base result elements to the screen."""
        super().draw()
        self.draw_text_center_x(
            19, "CONGRATULATIONS!", Color.YELLOW.value, size=22
        )


class LoseScene(BaseResultScene):
    """Represents the scene displayed when the player loses the game.

    Attributes:
        scene_name (SceneName): The unique identifier for this scene.
    """
    scene_name = SceneName.LOSE

    def __init__(self, app: App) -> None:
        """Initializes the LoseScene.

        Args:
            app (App): The main application instance managing the game state.
        """
        super().__init__(app)

    def draw(self) -> None:
        """Draws the losing message and base result elements to the screen."""
        super().draw()
        self.draw_text_center_x(19, "LOSE...", Color.BLUE.value, size=22)
