# rio-skills

りおのスキル置き場。`docs/` と `tests/` 以外の各フォルダが1つのスキル。使う側（rio-home・Claude Code・OpenCode）のスキルフォルダから、ジャンクションでつないで使う。

`docs/<スキル名>/` には人が読む説明資料を、`tests/<スキル名>/` にはテストの題材と結果を置く。どちらもスキルのフォルダの外なので、ジャンクションでつないでもエージェントは読まない。

| スキル | 内容 |
|---|---|
| [rio-video-studio](rio-video-studio/README.md) | ナレーションつきの動画を、構成・台本・見本・確認画面の順に作る |
| [rio-writing](rio-writing/README.md) | 日本語の文書を、原文の情報と意図を保ったまま直す。目次が崩れていればアウトラインから組み直す（Codex 向け） |

## つなぎ方

```powershell
New-Item -ItemType Junction -Path <使う側のスキルフォルダ>\<スキル名> -Target D:\Users\rio\Documents\Projects\rio-skills\<スキル名>
```
