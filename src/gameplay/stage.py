"""Stage management for gameplay progression, collisions, and rendering."""

from __future__ import annotations
from typing import TYPE_CHECKING

import pyxel

from ..constant import (
    Color, FPS, StageState, EnemyState, MISS_ANIM_TIME,
)
from ..parser import LevelConfig
if TYPE_CHECKING:
    from ..scenes.play import PlayScene
from .enemy_model import Enemy
from .enemy import (
    Akabei, Pinky, Aosuke, Guzuta,
    AkabeiExtra, PinkyExtra, AosukeExtra, GuzutaExtra,
)
from .map import Map
from .player import Player

HIT_SIZE = 8


class Stage:
    """Manage one playable stage and its game entities.

    A stage owns the map, player, enemies, timers, sound effects, and state
    transitions for a single level.

    Args:
        playscene: The gameplay scene that owns this stage.
        level: The zero-based index of the level configuration to use.
    """

    _enemy_schedule = [
        (False, 7), (True, 20), (False, 7), (True, 20),
        (False, 7), (True, 20), (False, 7), (True, -1),
    ]

    def __init__(self, playscene: PlayScene, level: int) -> None:
        """Initialize a stage and its game entities.

        Args:
            playscene: The gameplay scene that owns this stage.
            level: The zero-based index of the level configuration to use.
        """
        self.playscene = playscene
        self._level = level
        self.configs = self._get_configs()

        self.map = Map(self)

        self.player: Player
        self.enemies: list[Enemy]

        self.state: StageState
        self._schedule_index: int
        self.is_chase_mode: bool

        self._level_timer: int
        self._schedule_timer: int
        self._super_timer: int
        self._freeze_timer: int
        self._opening_timer: int

        self._current_bgm: int | None
        self._next_gum_sound: int
        self._gum_combo_timer: int

        self.reset()

    def _get_configs(self) -> LevelConfig:
        """Return the level configuration for this stage.

        Returns:
            The extra-stage configuration or the configured level settings.
        """
        if self.playscene.is_extra_stage:
            return LevelConfig(pacgum=6262, seed=6262)
        return self.playscene.app.settings.levels[self._level]

    def reset(self) -> None:
        """Reset the stage state, entities, timers, and audio state."""
        self.state = StageState.PLAY
        self._schedule_index = 0
        self.is_chase_mode = (
            self.__class__._enemy_schedule[self._schedule_index][0]
        )

        self._level_timer = 0
        self._schedule_timer = 0
        self._super_timer = 0
        self._freeze_timer = 0

        if self._is_first_play():
            self._opening_timer = 5 * FPS
        else:
            self._opening_timer = 2 * FPS

        self._current_bgm = None
        self._gum_combo_timer = 0
        self._next_gum_sound = 7

        self.map.reset_super_timer()
        self.player = Player(self, self.map)

        # ExtraStage
        if self.playscene.is_extra_stage:
            akabeiextra = AkabeiExtra(self, self.map, self.player)
            self.enemies = [
                akabeiextra,
                PinkyExtra(self, self.map, self.player),
                AosukeExtra(self, self.map, self.player, akabeiextra),
                GuzutaExtra(self, self.map, self.player),
            ]

        else:
            akabei = Akabei(self, self.map, self.player)
            self.enemies = [
                akabei,
                Pinky(self, self.map, self.player),
                Aosuke(self, self.map, self.player, akabei),
                Guzuta(self, self.map, self.player),
            ]

        for enemy in self.enemies:
            enemy.prepare_start()

    def update(self) -> None:
        """Advance the stage by one frame.

        Updates timers, handles collisions and state transitions, and then
        updates the map, player, and enemies when appropriate.
        """
        self._manage_sound()

        # 連続食いタイマーの更新
        if self._gum_combo_timer > 0:
            self._gum_combo_timer -= 1
            if self._gum_combo_timer == 0:
                self._next_gum_sound = 7  # 途切れたら7に戻す

        # 開幕メッセージ
        self._tick_opening_timer()
        if self._opening_timer > 0:
            return

        # 画面全体を停止
        self._tick_freeze_timer()
        if self._freeze_timer > 0:
            return

        # ゲーム自体の制限時間
        if self.state == StageState.PLAY:
            if self._level_timer >= self.configs.level_max_time * FPS:
                self.state = StageState.MISS_WAIT
                pyxel.stop()
                self.enemies = []
            self._level_timer += 1

        # クリアアニメーション
        if self.state == StageState.CLEAR_WAIT:
            self.state = StageState.CLEAR_ANIM
            self.map.start_flash(2 * FPS)
            self.enemies = []

        if self.state == StageState.CLEAR_ANIM:
            if self.map.wall_timer == 0:
                self.state = StageState.CLEAR

        # ミスアニメーション
        if self.state == StageState.MISS_WAIT:
            self.state = StageState.MISS_ANIM
            self.player.start_miss_anim()
            if self.playscene.app.is_sound_on:
                pyxel.play(0, 10)
            self.enemies = []

        if self.state == StageState.MISS_ANIM:
            if self.player.miss_timer == MISS_ANIM_TIME:
                self.state = StageState.MISS

        # タイマー管理
        if self.state == StageState.PLAY:
            if self._super_timer > 0:
                self._tick_super_timer()
            else:
                self._tick_schedule_timer()

        # 衝突判定
        if self.state == StageState.PLAY:
            self._handle_pacgum_collision()
        if self.state == StageState.PLAY:
            self._handle_super_pacgum_collision()
        if self.state == StageState.PLAY:
            self._handle_enemy_collision()

        # 衝突検知で即フリーズ
        if self._freeze_timer > 0:
            return

        # 更新
        self.map.update()

        if self.state in (StageState.PLAY, StageState.MISS_ANIM):
            self.player.update()

        for enemy in self.enemies:
            enemy.update()

    def _get_target_bgm(self) -> int | None:
        """Determine the background music that should currently be playing.

        Returns:
            The Pyxel music or sound identifier to play, or ``None`` when
            background music should be stopped.
        """
        if not self.playscene.app.is_sound_on:
            return None

        # 通常プレイ時以外（ミス、クリア、開幕演出中）はBGMなし
        if self.state != StageState.PLAY or self._opening_timer > 0:
            return None

        # 目玉状態（巣に帰っている途中）の敵がいるかチェック
        has_bitten_enemy = any(
            enemy.state == EnemyState.ONLY_EYE for enemy in self.enemies
        )

        # フリーズ中（敵を食べた瞬間のストップ）の処理
        if self._freeze_timer > 0:
            if self._current_bgm == 12:
                # 既に目玉BGM(12)が鳴っていたなら、止めずに流し続ける
                return 12
            else:
                # 最初の敵を食べてフリーズに入った瞬間などはBGMを止める
                return None

        if has_bitten_enemy:
            return 12  # 目玉の帰還BGM
        if self._super_timer > 0:
            return 9   # スーパー状態BGM
        return 6       # 通常サイレン

    def _manage_sound(self) -> None:
        """Synchronize the active background music with the stage state."""
        target_bgm = self._get_target_bgm()

        if self._current_bgm != target_bgm:
            if self._current_bgm is not None:
                pyxel.stop(0)  # 今のBGMを止める
            if target_bgm is not None:
                pyxel.play(0, target_bgm, loop=True)

            self._current_bgm = target_bgm

    def _tick_opening_timer(self) -> None:
        """Advance the opening timer and start the opening music if needed."""
        initial_frames = 5 * FPS if self._is_first_play() else 2 * FPS

        if self._opening_timer == initial_frames:
            if self._is_first_play() and self.playscene.app.is_sound_on:
                pyxel.playm(0)

        if self._opening_timer > 0:
            self._opening_timer -= 1

    def _is_first_play(self) -> bool:
        """Check whether this is the first stage of a no-miss game.

        Returns:
            True when the opening sequence should use the first-play duration.
        """
        if self._level == 0 and self.playscene.is_no_miss:
            return True
        return False

    def _tick_freeze_timer(self) -> None:
        """Decrease the collision freeze timer when it is active."""
        if self._freeze_timer > 0:
            self._freeze_timer -= 1

    def _tick_super_timer(self) -> None:
        """Advance the Super Pac-Man timer and restore normal enemy states."""
        self._super_timer -= 1

        if self._super_timer == 2 * FPS:
            for enemy in self.enemies:
                enemy.prepare_end_frightening(self._super_timer)

        if self._super_timer == 0:
            self.player.end_super()
            for enemy in self.enemies:
                enemy.end_frightening()

    def _tick_schedule_timer(self) -> None:
        """Advance the chase and scatter schedule for the enemies."""
        self._schedule_timer += 1

        t = self.__class__._enemy_schedule[self._schedule_index][1]
        if t == -1:
            return
        t *= FPS

        if self._schedule_timer > t:
            self._schedule_index += 1
            self.is_chase_mode = (
                self.__class__._enemy_schedule[self._schedule_index][0]
            )
            self._schedule_timer = 0

            for enemy in self.enemies:
                if enemy.state == EnemyState.NORMAL:
                    enemy.reverse_dir()

    def _handle_pacgum_collision(self) -> None:
        """Process the player's collision with a regular Pac-Gum."""
        if self.map.remove_pacgum(self.player.gx, self.player.gy):
            self.playscene.score += self.configs.points_per_pacgum
            self._play_gum_sound()
            if self.map.n_pacgum == 0:
                self.state = StageState.CLEAR_WAIT
                self._freeze_timer = 2 * FPS

    def _handle_super_pacgum_collision(self) -> None:
        """Process the player's collision with a Super Pac-Gum."""
        if self.map.remove_super_pacgum(self.player.gx, self.player.gy):
            self.playscene.score += self.configs.points_per_super_pacgum
            self._play_gum_sound()
            if self.map.n_pacgum == 0:
                self.state = StageState.CLEAR_WAIT
                self._freeze_timer = 2 * FPS

            else:
                self._super_timer = 10 * FPS
                if self.playscene.is_extra_stage:
                    self._super_timer = 5 * FPS
                for enemy in self.enemies:
                    enemy.become_frightening()

    def _handle_enemy_collision(self) -> None:
        """Process collisions between the player and active enemies."""
        for enemy in self.enemies:
            if (
                enemy.has_hitbox()
                and abs(self.player.px - enemy.px) < HIT_SIZE
                and abs(self.player.py - enemy.py) < HIT_SIZE
            ):
                if (self._super_timer > 0
                   and enemy.state == EnemyState.FRIGHTENING):
                    self.playscene.score += self.configs.points_per_ghosts
                    enemy.become_bitten()
                    if self.playscene.app.is_sound_on:
                        pyxel.play(2, 11)
                else:
                    self.state = StageState.MISS_WAIT
                    pyxel.stop()

                self._freeze_timer = FPS

    def _play_gum_sound(self) -> None:
        """Play the next Pac-Gum sound and update its combo timer."""
        if self.playscene.app.is_sound_on:
            # チャンネル1で再生（チャンネル0はサイレン用）
            pyxel.play(1, self._next_gum_sound)

        self._next_gum_sound = 8 if self._next_gum_sound == 7 else 7

        # 連続で食べたか判定する猶予時間
        # このフレーム以内に次を食べれば交互に鳴り続ける
        self._gum_combo_timer = 15

    def draw(self) -> None:
        """Draw the map, entities, opening message, and game statistics."""
        pyxel.cls(0)

        self.map.draw()
        self.player.draw()

        if self._opening_timer <= 2 * FPS:
            for enemy in self.enemies:
                enemy.draw()

        if self._opening_timer > 0:
            self._draw_opening_message()
        self._draw_game_stats()

    def _draw_opening_message(self) -> None:
        """Draw the ready message shown during the opening sequence."""
        writer = self.playscene.app.writer
        writer.draw_text_center_x(
            150, "READY？", col=Color.RED.value, size=12
        )

    def _draw_game_stats(self) -> None:
        """Draw the score, timer, level, and remaining-life indicators."""
        writer = self.playscene.app.writer

        y_top = 4
        y_bottom = 358

        # スコア (左上)
        writer.draw_text(
            10,
            y_top,
            f"SCORE: {self.playscene.score}",
            Color.WHITE.value,
            size=15
        )

        # 残り時間 (右上)
        time_left = max(
            0, self.configs.level_max_time - self._level_timer // FPS
        )
        writer.draw_text(
            300, y_top, f"TIME: {time_left}", Color.RED.value, size=15
        )

        # レベル (左下)
        if self.playscene.is_extra_stage:
            writer.draw_text(
                10, y_bottom, "EXTRA", Color.PINK.value, size=15
            )
        else:
            writer.draw_text(
                10,
                y_bottom,
                f"LEVEL: {self._level + 1}",
                Color.PINK.value,
                size=15
            )

        # 残機アイコン (中央下)
        lives = self.playscene.lives
        if lives > 0:
            icon_size = 16  # 画像のサイズ(16x16)
            gap = 4         # アイコン同士の隙間
            start_x = 225

            display_lives = min(lives, 10)

            for i in range(display_lives):
                x = start_x + i * (icon_size + gap)
                pyxel.blt(
                    x, y_bottom, 0, 16, 0, 16, 16, Color.BLACK.value
                )

            if lives > 10:
                plus_x = start_x + display_lives * (icon_size + gap)
                self.playscene.draw_text(
                    plus_x, y_bottom + 1, "＋", Color.WHITE.value, size=12
                )
