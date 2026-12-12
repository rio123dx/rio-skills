# 実装・拡張・保守

Rio Video Helper は、Chrome拡張（`extension/`）と、Goで書いた補助アプリ（`coapp/`）の2つからなる。拡張はページの動画と音声を見つけ、Native Messagingで補助アプリとつながる。補助アプリは、保存と変換のジョブをキューで処理する。この文書は、保守や機能追加をこれから担当する開発者が、コードを読む前に、部品の受け持ちと、どこで何が決まっているかをつかむためのものである。

## 責務

コードは次の部品に分かれ、それぞれが次のことを受け持つ。

| 部品 | 責務 |
|---|---|
| `extension/detectors` | ページのURL、通信（network）のContent-Typeと拡張子、DOMの`video`・`audio`・`source`を観測する。タブやページと候補を結びつけ、断片とRangeを整理する。 |
| `extension/background` | 候補、設定、ジョブ、履歴を扱い、CookieとRefererを集め、Goの補助アプリと通信する。認証値は、UIと履歴へ渡さない。 |
| `extension/sidepanel` | 一覧、設定、履歴、ヘルプの画面をPreactで作る。製品のUIで、配置は参考画像を基準にした。 |
| `coapp/internal/core` | キュー、最大同時数、取り消しと停止、保存、変換、出力の検査を受け持つ。サイト固有の分岐はUIへ入れない。 |
| `coapp/internal/plugins` | 解析と、FormatSelectorの作成と、追加サイトの登録を受け持つ。yt-dlp公式バイナリのextractorを使う。 |
| `coapp/internal/tools` | 同梱の実行ファイル、その引数、Cookieの一時ファイル、ffprobeを扱う。 |
| `coapp/internal/protocol` | 通信のアダプター。 |
| `coapp/internal/winutil` | Windows APIのアダプター。 |
| `coapp/internal/install` | 配布、登録、版の切り替えのアダプター。 |

## ファイル名の規則（Smartnaming）

ファイル名の規則は、SmartnamingのTOMLを取り込んで決める。ルールが複数あるときは、最初に一致するルールが優先される。

取り込む項目は次のとおり。

- 全体：`max_length`、`template`
- ルールごと（`[[rule]]`）：`url`、`max_length`、`template`、`directory`、`selector`、`force_doc_title`、`replace=[{from,to}]`

ルールの一致と置換は、次のように扱う。

- ホスト名で指定したルールは、サブドメインも対象にする。
- URLで指定したルールは、前方一致（prefix）で比べる。
- 置換は、JavaScriptの正規表現として扱う。

テンプレートでは、`%title`、`%hostname`、`%selector` と、追加の `{uploader}`、`{quality}`、`{date}` などを展開する。

現在の互換の差は、次のとおり。

- TOMLを書き出し直すとき、コメント、空行、書式は保たない。
- 未知のTOML項目は、黙って捨てずに、読み込みエラーにする。
- UIの旧 `replaceFrom/To` は、追加の単一の置換として扱う。TOMLの `replace` 配列は、順番どおりに保つ。
- Windowsのファイル名の禁則と予約名を適用し、実際に保存するときは150文字を上限にする。
- 同じ名前があるときは番号を付ける。排他的な予約ファイルを使い、同時に実行しても名前が競合しないようにする。

## 音声の言語と字幕

音声の言語は、オリジナルの言語を優先するか、任意の言語を優先するかで、決め方が変わる。

- オリジナルの言語を優先するとき：yt-dlpのextractorによる `language_preference` を使う。
- 任意の言語を優先するとき：優先する言語の並び順に、format fallbackを作る。言語コードは、2文字と3文字の両方（`ja` と `jpn`、`en` と `eng` など）を扱う。

字幕は、別ファイルでの保存と埋め込み、言語の指定、自動字幕を選べる。

## 出力形式の変換

出力の形式を変えるときは、変える先によって、次の処理をする。

| 変える先 | 処理 |
|---|---|
| コンテナの変更 | remuxする |
| MP3、M4A、OPUS | 音声を抽出する |
| 履歴から行うMP4への変換 | H.264とAACへ再エンコードする |
| MKV | codec copyする |

出力したファイルは、ffprobeに通す。

メタデータにある保護の情報は、表示できる。ただし、それだけを理由に、独自にサイトを禁止したり、保存を禁止したりはしない。実際の処理に失敗したときは、具体的なエラーを表示する。

## プラグイン

現時点のプラグインはJSONで書き、既存のyt-dlpの抽出器を登録する仕組みである。独自のアルゴリズムは、GoのExtractor実装か、yt-dlp側の開発として追加する。

`examples/fixture-plugin.json` を、設定の「サイトプラグイン」で読み込む。JSONには次のものを書く。

- `schemaVersion`：1
- `providers`：各プロバイダーに、`id`、`name`、`hosts`、`pathPrefix`、`badge`、`engine` を指定する。
- `engine`：`yt-dlp`

検出はパスの前方一致（prefix）で、抽出器の登録は対象のホストで扱う。名前とバッジのほかにUI部品を足す必要はなく、probe、download、queue、historyは共通のものを使う。

## 配布・更新

Windows x64のセットアップは、HKCUにある、ChromeとEdgeのNativeMessagingHostsに登録する。管理者権限は要らない。GoとNodeは、ビルドのときだけ使う。

ランタイムは、SHA-256を照合してからコピーする。版ごとのフォルダと、共通のデータは分けて置く。

更新は、ローカルの配布物から行う。rollbackでは、補助アプリへの参照と、拡張のファイルの両方を戻す。

## ブラウザとパネルを閉じたとき

ブラウザを完全に終了すると、未完了のジョブは中断する。サイドパネルを閉じても、backgroundのNative Messaging接続は保つ。

## 対応範囲と未確認の事項

自動配布のサーバー、署名、ストアでの公開は、今回は構築していない。

次の使い方は、追加の受入確認が必要である。

- 認証付きの実サイト
- 新しいPC
- 大きなライブを長時間使うこと

受入確認の状況は、`docs/verification/acceptance.md` にある。

## 検証・再現

検証は、型検査とテストのコマンドと、実際の拡張を動かすスクリプトで行う。

### コマンド

- `npm run typecheck`
- `npm test`
- `coapp` の中で、`go test ./...` と `go vet ./...`

### 実際の拡張での検証

| スクリプト | 確かめる内容 |
|---|---|
| `verify-browser.mjs` | YouTubeの動画 |
| `verify-sites.mjs` | YouTubeの音声、ニコニコ |
| `verify-formats.mjs` | Cookie、形式、字幕、言語、命名、キュー、パネル、変換、ライブ |
| `verify-dash-live.mjs` | — |
| `verify-install.mjs` | — |
| `verify-ui.mjs` | 幅320px、460px、600pxでの表示、日本語の長文、明暗 |

### Playwrightで検証するときの注意

Playwrightは、同梱のChromiumに、テスト用のプロファイルで拡張を読み込む。

- 同じ版のunpacked extensionは、プロファイル内の古いservice workerを再利用することがある。このため、検証には新しいプロファイルを使う。
- H.264の再生は、インストール済みのChromeで別に確かめる。
- 非同期のstorageの完了を待つときは、Promiseを `waitForFunction` の真偽判定に渡さない。実際の値を取得して待つ。

### 検証データと結果の扱い

- 検証用の動画、プロファイル、一時データは、Gitから除外した `tmp` に作る。
- 実機での導入記録、個人の設定、画面の画像は配布しない。
- ヘッドレスでの検証は、通常のWindowsとChromeで導入に成功した証拠にはしない。

---
