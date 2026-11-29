"""Text rendering utilities for the Pyxel application."""

import pyxel

from ..constant import ASSET_DIR


class Writer:
    """Render text using the game's bundled fonts."""

    def __init__(self) -> None:
        """Initialize the available font sizes from the bundled font file."""
        font_path = str(
            ASSET_DIR / "Melonano_Ver.1.31" / "Melonano_Ver.1.31.ttf"
        )

        self._fonts = {
            12: pyxel.Font(font_path, 12),
            15: pyxel.Font(font_path, 15),
            18: pyxel.Font(font_path, 18),
            19: pyxel.Font(font_path, 19),
            22: pyxel.Font(font_path, 22),
            38: pyxel.Font(font_path, 38)
        }

    def draw_text(
        self, x: int, y: int, text: str, col: int, size: int | None = None
    ) -> None:
        """Draw text at the specified position.

        Args:
            x: Horizontal position of the text.
            y: Vertical position of the text.
            text: Text to render.
            col: Pyxel color index used for rendering.
            size: Font size to use, or the default Pyxel font if unavailable.
        """

        if size is not None and size in self._fonts:
            font = self._fonts[size]
            pyxel.text(x, y, text, col, font=font)
        else:
            pyxel.text(x, y, text, col)

    def draw_text_center_x(
        self, y: int, text: str, col: int,
        size: int | None = None, cx: int | None = None
    ) -> None:
        """Draw text centered around a horizontal coordinate.

        Args:
            y: Vertical position of the text.
            text: Text to render.
            col: Pyxel color index used for rendering.
            size: Font size to use, or the default Pyxel font if unavailable.
            cx: Horizontal center coordinate, defaulting to the screen center.
        """

        if cx is None:
            cx = pyxel.width // 2

        if size is not None and size in self._fonts:
            font = self._fonts[size]
            char_width = size
            text_width = len(text) * char_width
            start_x = cx - (text_width // 2)
            pyxel.text(start_x, y, text, col, font=font)
        else:
            char_width = 4
            text_width = len(text) * char_width
            start_x = cx - (text_width // 2)
            pyxel.text(start_x, y, text, col)
