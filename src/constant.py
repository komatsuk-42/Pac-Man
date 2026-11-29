"""Constants and enumerations shared throughout the game."""

from enum import Enum, auto
import sys
from pathlib import Path

import pyxel


# Common
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parents[1]

ASSET_DIR = BASE_DIR / "asset"


class Color(Enum):
    """Colors available in the Pyxel palette."""

    BLACK = 0
    BLUE = 1
    WHITE = 2
    YELLOW = 3
    PEACH = 4
    RED = 5
    PINK = 6
    LIGHT_BLUE = 7
    ORANGE = 8
    GRAY = 9


DEFAULT_COLOR = Color.RED.value
FPS = 30


# Scene
INPUT_KEYS = {
    pyxel.KEY_A: "A", pyxel.KEY_B: "B", pyxel.KEY_C: "C", pyxel.KEY_D: "D",
    pyxel.KEY_E: "E", pyxel.KEY_F: "F", pyxel.KEY_G: "G", pyxel.KEY_H: "H",
    pyxel.KEY_I: "I", pyxel.KEY_J: "J", pyxel.KEY_K: "K", pyxel.KEY_L: "L",
    pyxel.KEY_M: "M", pyxel.KEY_N: "N", pyxel.KEY_O: "O", pyxel.KEY_P: "P",
    pyxel.KEY_Q: "Q", pyxel.KEY_R: "R", pyxel.KEY_S: "S", pyxel.KEY_T: "T",
    pyxel.KEY_U: "U", pyxel.KEY_V: "V", pyxel.KEY_W: "W", pyxel.KEY_X: "X",
    pyxel.KEY_Y: "Y", pyxel.KEY_Z: "Z",
    pyxel.KEY_0: "0", pyxel.KEY_1: "1", pyxel.KEY_2: "2", pyxel.KEY_3: "3",
    pyxel.KEY_4: "4", pyxel.KEY_5: "5", pyxel.KEY_6: "6", pyxel.KEY_7: "7",
    pyxel.KEY_8: "8", pyxel.KEY_9: "9",
    pyxel.KEY_SPACE: " "
}


class SceneName(str, Enum):
    """Identifiers for the scenes available in the application."""

    ADMIN_LOGIN = "admin_login"
    ADMIN_MENU = "admin_menu"
    TITLE = "title"
    TUTORIAL = "tutorial"
    RANKING = "ranking"
    TITLE_SETTING = "title_setting"
    PLAY = "play"
    PAUSE = "pause"
    PLAY_SETTING = "play_setting"
    WIN = "win"
    LOSE = "lose"
    MOVIE = "movie"


# GamePlay
class Direction(Enum):
    """Cardinal movement directions used by game entities."""

    UP = 1
    RIGHT = 2
    DOWN = 4
    LEFT = 8


DIRECTION_TO_OFFSET = {
    Direction.UP: (0, -1),
    Direction.RIGHT: (1, 0),
    Direction.DOWN: (0, 1),
    Direction.LEFT: (-1, 0),
}


class StageState(Enum):
    """States that control the progress of a game stage."""

    PLAY = auto()
    CLEAR = auto()
    CLEAR_WAIT = auto()
    CLEAR_ANIM = auto()
    MISS = auto()
    MISS_WAIT = auto()
    MISS_ANIM = auto()


class EnemyState(Enum):
    """States that control enemy behavior and appearance."""

    NORMAL = auto()
    FRIGHTENING = auto()
    BITTEN = auto()
    ONLY_EYE = auto()
    WAITING = auto()


class CharacterName(Enum):
    """Character identifiers and their default display colors."""

    PACMAN = Color.YELLOW.value
    AKABEI = Color.RED.value
    PINKY = Color.PINK.value
    AOSUKE = Color.LIGHT_BLUE.value
    GUZUTA = Color.ORANGE.value


class PlayerSpeed(float, Enum):
    """Multipliers controlling the player's movement speed."""

    SLOW = 0.8
    NORMAL = 1.0
    FAST = 2.0


MAX_SPEED = 8
MISS_ANIM_INTERVAL = 5
MISS_ANIM_FRAMES = 15
MISS_ANIM_TIME = MISS_ANIM_INTERVAL * MISS_ANIM_FRAMES
