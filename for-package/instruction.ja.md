*このプロジェクトは、42 のカリキュラムの一環として kkitagaw と komatsuk によって作成されました。*

また、このコンテンツはファンメイドコンテンツであり、「パックマン及び自社IPゲームシリーズ」ファンメイドコンテンツポリシー（https://www.pacman.com/jp/policy/fanmade.php）のもと制作されています。

# Pac-Man パッケージの使い方

このパッケージには、ゲームを実行するためのファイルと、初期設定ファイルが含まれています。

同梱物は次のとおりです。

- `pacman-linux`：Linux 用のゲームの実行ファイル
- `pacman-windows.exe`：Windows 用のゲームの実行ファイル
- `asset/`：ゲームで使用する画像・音声などの素材
- `setting.json`：ゲームの設定ファイル
- `LICENSE`：Pyxel のライセンス

## 実行方法

使用する OS に対応した実行ファイルを選び、実行ファイルと同じディレクトリで実行してください。

### Linux

```
./pacman-linux
```

### Windows

PowerShell またはコマンドプロンプトで、次のコマンドを実行してください。

```
.\pacman-windows.exe
```

引数を指定せずに実行した場合は、実行ファイルと同じディレクトリにある `setting.json` が自動的に読み込まれます。

別の設定ファイルを使用する場合は、`-s` または `--setting` オプションで指定します。

```
./pacman-linux -s=custom-setting.json
```

Windows の場合は、次のように実行します。

```
.\pacman-windows.exe -s=custom-setting.json
```

設定ファイルは、ファイル名だけでなく絶対パスでも指定できます。

```
./pacman-linux --setting=/path/to/custom-setting.json
```

Windows の場合は、Windows 形式のパスを指定します。

```
.\pacman-windows.exe --setting=C:\path\to\custom-setting.json
```

## 設定ファイル

設定ファイルは JSON 形式で記述します。配布時の `setting.json` をコピーして編集することを推奨します。

### 基本設定

| 項目 | 内容 |
| --- | --- |
| `highscore_filename` | ハイスコアを保存するファイル名 |
| `lives` | ゲーム開始時の残機数 |
| `screen_mode` | 画面表示モード。`0`〜`2` の整数を指定します |
| `levels` | ステージごとの設定を並べた配列 |

### ステージ設定

`levels` の各要素に、1ステージ分の設定を記述します。

| 項目 | 内容 |
| --- | --- |
| `width` | ステージのマップ幅。`10`〜`20` の整数 |
| `height` | ステージのマップ高さ。`10`〜`20` の整数 |
| `pacgum` | ステージに配置するパックガムの数 |
| `points_per_pacgum` | パックガムを1個取得したときの得点 |
| `points_per_super_pacgum` | スーパーパックガムを1個取得したときの得点 |
| `points_per_ghosts` | イジケ状態のゴーストを1体食べたときの得点 |
| `seed` | マップ生成に使用する乱数のシード |
| `level_max_time` | ステージの制限時間 |

`levels` が空の場合は、ゲームの既定ステージ設定が使用されます。設定値が不正な場合も、その値を除外して既定値が使用されることがあります。

## ライセンスと再配布

同梱の `LICENSE` は Pyxel に適用されるライセンスです。このパッケージの再配布は禁止します。その他の素材やソースコードの利用については、それぞれの権利関係を確認してください。
