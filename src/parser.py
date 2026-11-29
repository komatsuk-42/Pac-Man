"""Load, validate, and recover game settings from JSON files."""

import json
import logging
from typing import List, Any, Dict

from pydantic import BaseModel, Field, ValidationError, field_validator

logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


class LevelConfig(BaseModel):
    """Configuration values for a single game level."""

    width: int = Field(default=15, ge=10, le=20)
    height: int = Field(default=15, ge=10, le=20)
    pacgum: int = Field(default=42, ge=4)
    points_per_pacgum: int = Field(default=10, ge=0)
    points_per_super_pacgum: int = Field(default=50, ge=0)
    points_per_ghosts: int = Field(default=200, ge=0)
    seed: int = Field(default=42)
    level_max_time: int = Field(default=90, ge=1)


def create_default_levels() -> List[LevelConfig]:
    """Create the default set of ten level configurations.

    Returns:
        A list of level configurations with distinct default seeds.
    """
    return [LevelConfig(seed=42+i) for i in range(10)]


class GameSettings(BaseModel):
    """Validated settings shared by the application and game scenes."""

    highscore_filename: str = Field(default="highscore.json", min_length=1)
    lives: int = Field(default=5, ge=1)
    screen_mode: int = Field(default=0, ge=0, le=2)
    levels: List[LevelConfig] = Field(default_factory=create_default_levels)

    @field_validator("levels")
    @classmethod
    def fallback_if_empty_list(cls, v: List[LevelConfig]) -> List[LevelConfig]:
        """Replace an empty level list with the default configurations.

        Args:
            v: The level configurations supplied during validation.

        Returns:
            The supplied levels, or the default levels when the list is empty.
        """
        if len(v) == 0:
            logger.warning("Levels list is empty. Falling back to default.")
            return create_default_levels()
        return v


def _remove_invalid_data(
    data: Dict[str, Any], loc: tuple[int | str, ...]
) -> None:
    """Remove a value at a validation-error location from nested data.

    Args:
        data: The parsed settings data to modify.
        loc: The dictionary keys and list indexes locating the invalid value.
    """
    current = data
    for i, key in enumerate(loc):
        if i == len(loc) - 1:
            if isinstance(current, dict) and key in current:
                del current[key]
            elif (
                isinstance(current, list)
                and isinstance(key, int)
                and key < len(current)
            ):
                current[key] = {}
        else:
            if isinstance(current, dict) and isinstance(key, str):
                if key not in current:
                    break
                current = current[key]
            elif isinstance(current, list) and isinstance(key, int):
                if key >= len(current) or key < -len(current):
                    break
                current = current[key]
            else:
                break


def parse_input_file(file_path: str) -> GameSettings:
    """Parse and validate settings from a JSON file.

    Lines whose first non-whitespace character is ``#`` are ignored. Invalid
    values are removed and validation is retried until valid settings are
    produced. File and JSON errors result in default settings.

    Args:
        file_path: Path to the JSON settings file.

    Returns:
        The validated game settings, or default settings if the file cannot be
        read or decoded.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            json_string = "".join(
                line for line in f if not line.lstrip().startswith('#')
            )
        data = json.loads(json_string)
        if not isinstance(data, dict):
            logger.warning(
                "Root JSON is not an object. Falling back to default settings."
                )
            data = {}

    except Exception as e:
        logger.error(
            f"Failed to read or decode '{file_path}': {e}. "
            "Falling back to default settings."
            )
        return GameSettings()

    while True:
        try:
            return GameSettings(**data)
        except ValidationError as e:
            for error in e.errors():
                loc_str = ".".join(str(x) for x in error["loc"])
                logger.warning(
                    f"[{loc_str}] {error['msg']}. Falling back to default."
                )
                _remove_invalid_data(data, error["loc"])


# if __name__ == "__main__":
#    import os

#    def check_behavior(test_name: str, json_content: str):
#        test_file = "temp_test_setting.json"

#        with open(test_file, 'w', encoding='utf-8') as f:
#            f.write(json_content)

#        print(f"--- 【確認】{test_name} ---")

#        result = parse_input_file(test_file)
#        print(f"パース結果:\n{result}\n")

#        if os.path.exists(test_file):
#            os.remove(test_file)

#    normal_json = """
#    # comment
#    {
#        "highscore_filename": "my_score.json",
#        "lives": 3,
#        "levels": [

#        ]
#    }
#    """
#    check_behavior("正常系（コメントと一部省略された値）", normal_json)

#    type_error_json = """
#    {
#        "highscore_filename": "score.json",
#        "lives": "five",
#        "levels": [
#            {
#                "width": "ten",
#                "height": 10
#            }
#        ]
#    }
#    """
#    check_behavior("異常系（数値にStringが入っている）", type_error_json)


#    negative_value_json = """
#    {
#        "lives": -1,
#        "levels": [
#            {
#                "width": -5,
#                "height": 0,
#                "points_per_ghosts": -100
#            }
#        ]
#    }
#    """
#    check_behavior("異常系（負の値や0が含まれている）", negative_value_json)


#    not_object_json = """
#    [
#        {
#            "highscore_filename": "score.json",
#            "lives": 5
#        }
#    ]
#    """
#    check_behavior("異常系（Root JSON is not an object）", not_object_json)


#    print("--- 【確認】異常系（ファイルが存在しない場合） ---")
#    result = parse_input_file("not_exist_file.json")
#    print(f"パース結果:\n{result}\n")
