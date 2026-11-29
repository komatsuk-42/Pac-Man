"""Application entry point and scene manager for the Pac-Man game."""

from __future__ import annotations

import pyxel

from .constant import ASSET_DIR, SceneName, PlayerSpeed
from .parser import GameSettings
from .scenes import (
    Scene, AdminLoginScene, AdminMenuScene, TitleScene, TutorialScene,
    RankingScene, TitleSettingScene, PlayScene, PauseScene,
    PlayingSettingScene, WinScene, LoseScene, MovieScene,
)
from .util import Writer


class App:
    """Manage the Pyxel application and its available game scenes.

    The application owns the shared game settings and state, creates every
    scene, and delegates the update and draw calls to the current scene.

    Args:
        settings: The validated game settings used by the application.
    """

    def __init__(self, settings: GameSettings):
        """Initialize the application and start the Pyxel game loop.

        Args:
            settings: The validated game settings used to configure the game.
        """
        self.settings = settings

        pyxel.init(450, 375, title="pacman")
        pyxel.load(str(ASSET_DIR / "my_resource.pyxres"))
        pyxel.screen_mode(self.settings.screen_mode)

        self.scenes: dict[SceneName, Scene] = {
            SceneName.ADMIN_LOGIN: AdminLoginScene(self),
            SceneName.ADMIN_MENU: AdminMenuScene(self),
            SceneName.TITLE: TitleScene(self),
            SceneName.TUTORIAL: TutorialScene(self),
            SceneName.RANKING: RankingScene(self),
            SceneName.TITLE_SETTING: TitleSettingScene(self),
            SceneName.PLAY: PlayScene(self),
            SceneName.PAUSE: PauseScene(self),
            SceneName.PLAY_SETTING: PlayingSettingScene(self),
            SceneName.WIN: WinScene(self),
            SceneName.LOSE: LoseScene(self),
            SceneName.MOVIE: MovieScene(self),
        }

        self.writer = Writer()

        self.is_sound_on = True
        self.is_admin_login = False

        self.is_cheat_mode = False
        self.is_invincible = False
        self.player_speed = PlayerSpeed.NORMAL
        self.is_ghost_freeze = False

        self.scene = self.scenes[SceneName.TITLE]
        pyxel.run(self.update, self.draw)

    def change_scene(
            self, new_scene: SceneName,
            reset: bool = False, return_to: SceneName | None = None
    ) -> None:
        """Switch the current scene.

        Args:
            new_scene: The identifier of the scene to activate.
            reset: Whether to reset the selected scene before activating it.
            return_to: The scene to return to after the selected scene, when
                applicable.
        """
        scene = self.scenes[new_scene]
        if reset:
            scene.reset(return_to=return_to)
        self.scene = scene

    def update(self) -> None:
        """Update the currently active scene by one frame."""
        self.scene.update()

    def draw(self) -> None:
        """Clear the screen and draw the currently active scene."""
        pyxel.cls(0)
        self.scene.draw()

# if __name__ == "__main__":
#    # INFOをWARNINGに書き換えればエラーログのみが出力される
#    import logging
#    logging.basicConfig(
#        level=logging.INFO,
#        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
#    )
#    App()
