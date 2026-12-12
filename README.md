# rio-skills

りおのスキル置き場。各フォルダが1つのスキル。使う側（rio-home・Claude Code・OpenCode）のスキルフォルダから、ジャンクションでつないで使う。

| スキル | 内容 |
|---|---|
| [rio-video-studio](rio-video-studio/README.md) | ナレーションつきの動画を、構成・台本・見本・確認画面の順に作る |
| [rio-writing](rio-writing/README.md) | 読み手と目的に合わせて日本語の文章を設計・執筆・推敲・評価する |

## つなぎ方

```powershell
New-Item -ItemType Junction -Path <使う側のスキルフォルダ>\<スキル名> -Target D:\Users\rio\Documents\Projects\rio-skills\<スキル名>
```
