"""Utilities for detecting keyboard and gamepad input."""

import pyxel


class InputDetector:
    """Provide common input checks for keyboard and gamepad controls.

    This class draws some inspiration from the code at the following link.
    https://zenn.dev/slm/articles/2c0ff60bd7841f
    """

    UP = [
        pyxel.KEY_UP,
        pyxel.GAMEPAD1_BUTTON_DPAD_UP,
        pyxel.KEY_W,
    ]

    DOWN = [
        pyxel.KEY_DOWN,
        pyxel.GAMEPAD1_BUTTON_DPAD_DOWN,
        pyxel.KEY_S,
    ]

    LEFT = [
        pyxel.KEY_LEFT,
        pyxel.GAMEPAD1_BUTTON_DPAD_LEFT,
        pyxel.KEY_A,
    ]

    RIGHT = [
        pyxel.KEY_RIGHT,
        pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT,
        pyxel.KEY_D,
    ]

    @classmethod
    def is_pressed(cls, key: list[int]) -> bool:
        """Check whether any key in a control group is currently pressed.

        Args:
            key: Pyxel key or button constants to check.

        Returns:
            True if at least one input is currently pressed.
        """
        for k in key:
            if pyxel.btn(k):
                return True
        return False

    @classmethod
    def is_just_pressed(cls, key: list[int]) -> bool:
        """Check whether any key in a control group was just pressed.

        Args:
            key: Pyxel key or button constants to check.

        Returns:
            True if at least one input was pressed during this frame.
        """
        for k in key:
            if pyxel.btnp(k):
                return True
        return False

    @classmethod
    def is_released(cls, key: list[int]) -> bool:
        """Check whether any key in a control group was released.

        Args:
            key: Pyxel key or button constants to check.

        Returns:
            True if at least one input was released during this frame.
        """
        for k in key:
            if pyxel.btnr(k):
                return True
        return False
