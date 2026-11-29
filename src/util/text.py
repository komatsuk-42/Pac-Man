"""Text input utilities for Pyxel interfaces."""

import pyxel

from ..constant import INPUT_KEYS


class TextField:
    """Manage editable text entered through the configured input keys."""

    def __init__(self, max_length: int = 10) -> None:
        """Initialize a text field.

        Args:
            max_length: Maximum number of characters accepted by the field.
        """
        self.text = ""
        self.max_length = max_length

    def update(self) -> None:
        """Append newly pressed characters and handle backspace input."""
        for key_const, char in INPUT_KEYS.items():
            if pyxel.btnp(key_const):
                if len(self.text) < self.max_length:
                    self.text += char

        if pyxel.btnp(pyxel.KEY_BACKSPACE, 15, 4):
            if len(self.text) > 0:
                self.text = self.text[:-1]

    def reset(self) -> None:
        """Clear all text currently stored in the field."""
        self.text = ""

    def is_empty(self) -> bool:
        """Check whether the field contains only whitespace or no text.

        Returns:
            True if the field is empty after removing surrounding whitespace.
        """
        return len(self.text.strip()) == 0

    def get_display_text(self, is_password: bool = False) -> str:
        """Return the field text for display.

        Args:
            is_password: Whether to mask each character with an asterisk.

        Returns:
            The entered text, either plainly or masked.
        """
        if is_password:
            return "*" * len(self.text)
        return self.text
