import argparse
import sys
from pathlib import Path

from src import (
    App, parse_input_file, BASE_DIR,
)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mimic Pac-man")

    # Excutable file
    if getattr(sys, "frozen", False):
        parser.add_argument(
            "-s", "--setting", default="setting.json",
            help="オプション。ゲームの設定ファイル (json)"
        )

    # Python script
    else:
        parser.add_argument("setting", help="ゲームの設定ファイル (json)")

    args = parser.parse_args()

    setting_path = Path(args.setting)
    if not setting_path.is_absolute() and not setting_path.exists():
        setting_path = BASE_DIR / setting_path

    setting = parse_input_file(str(setting_path))

    App(setting)
