# rio-video-studio

素材から動画を作るスキル。確認画面で、素材・構成・台本・見本・完成した動画を見てもらう。出来上がりは 1920×1080 の MP4 と SRT の字幕ファイル。

流れは [SKILL.md](SKILL.md) にある。

りおが作った説明動画のスキル（explainer-video）を、家の道具に合わせたもの。これから家用に育てていく。復元の記録は rio-home の `work_history/20261024_ビデオスキル復元/` にある。

## 構成

```
SKILL.md                      スキル本体（工程・確認の場面・仕上がりの観点）
references/tools.md           使う道具と確認方法、Gemini（agy）・Codex CLI・VOICEVOX CORE の使い方
references/toolbox.md         基本の道具で足りないときの候補
references/checks.md          渡す前の確認項目
assets/viewer/index.html      確認画面のテンプレート
assets/viewer/schema.json     確認画面のデータ（data.js）のスキーマ
scripts/check_viewer.py       data.js をスキーマと整合性で確かめる
scripts/serve_viewer.py       確認画面を表示する簡易サーバー（動画の頭出しに対応）
```

## 確認画面のデータを確かめる

```
uv run --with jsonschema python scripts/check_viewer.py <確認画面のフォルダ>/data.js
```

## 確認画面を表示する

```
python scripts/serve_viewer.py <確認画面のフォルダ> [ポート]
```
