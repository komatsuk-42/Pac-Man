*This project was created by kkitagaw and komatsuk as part of the 42 curriculum.*

This content is fan-made content and was created under the “Pac-Man and Its IP Game Series” Fan-Made Content Policy (https://www.pacman.com/jp/policy/fanmade.php).

# How to Use the Pac-Man Package

This package contains the files required to run the game and the initial configuration file.

The package contains the following files and directories:

- `pacman-linux`: the game executable for Linux
- `pacman-windows.exe`: the game executable for Windows
- `asset/`: images, sounds, and other resources used by the game
- `setting.json`: the game configuration file
- `LICENSE`: the Pyxel license

## How to Run

Select the executable for your operating system and run it from the same directory as the executable.

### Linux

```
./pacman-linux
```

### Windows

Open PowerShell or Command Prompt in the same directory as the executable and run the following command:

```
.\pacman-windows.exe
```

When no arguments are specified, `setting.json` in the same directory as the executable is loaded automatically.

To use a different configuration file, specify it with the `-s` or `--setting` option.

```
./pacman-linux -s=custom-setting.json
```

On Windows, run the following command:

```
.\pacman-windows.exe -s=custom-setting.json
```

The configuration file can be specified by filename or by absolute path.

```
./pacman-linux --setting=/path/to/custom-setting.json
```

On Windows, specify the path in Windows format.

```
.\pacman-windows.exe --setting=C:\path\to\custom-setting.json
```

## Configuration File

The configuration file is written in JSON format. We recommend copying the distributed `setting.json` and editing the copy.

### Basic Settings

| Item | Description |
| --- | --- |
| `highscore_filename` | The filename used to save the high score |
| `lives` | The number of lives at the start of the game |
| `screen_mode` | The screen display mode. Specify an integer from `0` to `2` |
| `levels` | An array containing the settings for each stage |

### Stage Settings

Each element of `levels` contains the settings for one stage.

| Item | Description |
| --- | --- |
| `width` | The width of the stage map. An integer from `10` to `20` |
| `height` | The height of the stage map. An integer from `10` to `20` |
| `pacgum` | The number of Pac-Gums placed in the stage |
| `points_per_pacgum` | The points awarded for collecting one Pac-Gum |
| `points_per_super_pacgum` | The points awarded for collecting one Super Pac-Gum |
| `points_per_ghosts` | The points awarded for eating one frightened ghost |
| `seed` | The random seed used to generate the map |
| `level_max_time` | The time limit for the stage |

If `levels` is empty, the game's default stage settings are used. If a setting is invalid, the invalid value may be excluded and the default value used instead.

## License and Redistribution

The included `LICENSE` applies to Pyxel. Redistribution of this package is prohibited. For the use of other assets and source code, check the applicable rights for each item.