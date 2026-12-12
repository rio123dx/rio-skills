# Rio Video Helper 実装と保守

Rio Video Helperは、Chrome拡張とGoの補助アプリからなり、ブラウザで開いたページの動画や音声を保存する。拡張がページから動画や音声の候補を見つけ、補助アプリが解析、保存、変換を受け持つ。拡張と補助アプリは、Native Messagingで通信する。

この文書は、保守や機能追加をこれから担当する開発者に向けて、コードの受け持ち、機能ごとの決まり、配布と検証の方法をまとめる。コードを読む前に読むことを想定している。

## 全体の構成

コードは、Chrome拡張の `extension` と、Goの補助アプリの `coapp` に分かれる。

### Chrome拡張

| ディレクトリ | 受け持つこと |
|---|---|
| `extension/detectors` | ページのURL、ネットワークのContent-Typeと拡張子、DOMの `video`・`audio`・`source` 要素を見る。見つけた候補をタブやページと結び付け、断片やRange（HTTPの範囲指定）を整理する。 |
| `extension/background` | 候補、設定、ジョブ、履歴を受け持つ。CookieとRefererを集め、Goの補助アプリと通信する。認証値は、UIと履歴へ渡さない。 |
| `extension/sidepanel` | Preactで、一覧、設定、履歴、ヘルプの画面を作る。製品として使うUIで、配置は参考画像を基準にしている。 |

### Goの補助アプリ

| ディレクトリ | 受け持つこと |
|---|---|
| `coapp/internal/core` | キュー、最大同時数、取り消しと停止、保存、変換、出力の検査を受け持つ。サイト固有の分岐は、UIへ入れない。 |
| `coapp/internal/plugins` | 解析と `FormatSelector` の作成、追加サイトの登録をする。抽出には、yt-dlp公式バイナリのextractorを使う。 |
| `coapp/internal/tools` | 同梱の実行ファイルとその引数、Cookieの一時ファイル、ffprobeを扱う。 |
| `coapp/internal/protocol` | 通信のアダプター。 |
| `coapp/internal/winutil` | Windows APIのアダプター。 |
| `coapp/internal/install` | 配布、登録、版の切り替えのアダプター。 |

### 拡張と補助アプリのつながり

拡張のbackgroundは、Native Messagingで補助アプリとつながる。サイドパネルを閉じても、backgroundのNative Messaging接続は保つ。ブラウザを完全に終了すると、終わっていないジョブは中断する。

## ファイル名（Smartnaming）

Smartnamingは、保存するファイルの名前を、TOMLで書いた設定とルールから組み立てる。

### 設定の形式

TOMLから、次の項目を取り込む。

- 全体の項目：`max_length`、`template`
- ルールごとの項目（`[[rule]]`）：`url`、`max_length`、`template`、`directory`、`selector`、`force_doc_title`、`replace=[{from,to}]`

### ルールの当てはめ方

複数のルールが一致するときは、最初に一致したルールが優先する。

- ホスト名で指定したルールは、そのサブドメインにも当てはまる。
- URLで指定したルールは、前方一致（prefix）で当てはめる。
- 置換は、JavaScriptの正規表現で行う。
- 名前の組み立てでは、`%title`、`%hostname`、`%selector` と、追加の `{uploader}`、`{quality}`、`{date}` などを展開する。

### 保存するときのファイル名

実際に保存するときは、Windowsのファイル名の禁則と予約名に従い、長さは150文字を上限とする。同じ名前のファイルがあるときは、番号を付ける。排他的な予約ファイルを使い、同時に実行したときの競合も防ぐ。

### 現在の互換差

- 設定を書き出し直すと、コメント、空行、書式は保たれない。
- 知らないTOMLの項目は、黙って捨てずに、読み込みのエラーにする。
- UIの旧 `replaceFrom`・`replaceTo` は、追加の単一の置換として扱う。TOMLの `replace` 配列は、書かれた順番のまま保持する。

## 音声の言語と字幕

音声の言語の選び方は、オリジナルの言語を優先するか、任意の言語を優先するかで変わる。

- オリジナルを優先するときは、yt-dlpのextractorによる `language_preference` を使う。
- 任意の言語を優先するときは、言語の並び順のとおりにformat fallbackを作る。言語コードは、2文字と3文字の両方（`ja` と `jpn`、`en` と `eng` など）を扱う。

字幕では、別のファイルへの保存と動画への埋め込み、言語の指定、自動字幕を選べる。

## 出力形式と変換

出力形式ごとの処理は次のとおり。

| 出力 | 処理 |
|---|---|
| コンテナの変更 | remux（コンテナの詰め替え） |
| MP3、M4A、OPUS | 音声の抽出 |
| 履歴でのMP4変換 | H.264とAACへの再エンコード |
| MKV | codec copy（コーデックをそのままコピー） |

出力したファイルは、ffprobeを通して検査する。

## 保護情報とエラーの表示

メタデータにある保護の情報は、表示できる。ただし、その情報だけを理由に、独自にサイトを禁止したり、保存を禁止したりはしない。実際の処理に失敗したときは、具体的なエラーを表示する。

## サイトプラグイン

サイトプラグインは、JSONファイルで書き、追加のサイトを既存のyt-dlp抽出器に登録する。設定の「サイトプラグイン」から読み込む。例は `examples/fixture-plugin.json` にある。

JSONの形式は次のとおり。

- `schemaVersion` は `1` にする。
- `providers` の各項目に、`id`、`name`、`hosts`、`pathPrefix`、`badge`、`engine` を指定する。`engine` は `yt-dlp` にする。
- 検出はパスの前方一致（`pathPrefix`）で行い、抽出の登録は対象のホスト（`hosts`）について行う。

プラグインを足すときに要るUIは、名前とバッジだけで、ほかのUI部品を追加する必要はない。probe、download、queue、historyは、共通のものを使う。

現時点のJSONプラグインは、既存のyt-dlp抽出器を登録する仕組みである。独自のアルゴリズムは、GoのExtractorの実装として、またはyt-dlp側の開発として追加する。

## 配布と更新

Windows x64向けのセットアップは、HKCUにあるChromeとEdgeの `NativeMessagingHosts` に登録する。管理者権限は要らない。GoとNodeは、ビルドのときだけ使う。

- ランタイムは、SHA-256を照合してからコピーする。
- 版ごとのフォルダと、共通のデータを分けて置く。
- 更新は、ローカルの配布物から行う。
- rollback（前の版に戻す操作）では、補助アプリへの参照と、拡張のファイルの両方を戻す。

## 対応範囲と未確認の事項

自動配布サーバー、署名、ストアでの公開は、今回は構築していない。

受入確認の状況は、`docs/verification/acceptance.md` を見る。次の使い方は、追加の受入確認が必要である。

- 認証付きの実際のサイト
- 新しいPC
- 大きなライブの長時間の利用

ヘッドレスでの検証は、通常のWindowsとChromeで導入に成功したことの証拠にしない。

## 検証

### コマンドによる検査

`npm run typecheck` と `npm test` を実行し、`coapp` の中で `go test ./...` と `go vet ./...` を実行する。

### 実際の拡張での検証

実際の拡張を読み込んで確かめるスクリプトは次のとおり。

| スクリプト | 確かめるもの |
|---|---|
| `verify-browser.mjs` | YouTubeの動画 |
| `verify-sites.mjs` | YouTubeの音声、ニコニコ |
| `verify-formats.mjs` | Cookie、形式、字幕、言語、命名、キュー、パネル、変換、ライブ |
| `verify-ui.mjs` | 幅320px、460px、600pxでの表示、日本語の長い文、明暗の表示 |

このほかに、`verify-dash-live.mjs` と `verify-install.mjs` がある。

### Playwrightで検証するときの注意

Playwrightは、同梱のChromiumに、テスト用のプロファイルで拡張を読み込む。

- 検証には、新しいプロファイルを使う。同じ版のunpacked extensionが、プロファイルの中の古いservice workerを再利用することがあるため。
- H.264の再生は、インストール済みのChromeで別に確かめる。
- 非同期のstorageの完了を待つときは、Promiseを `waitForFunction` の真偽の判定に渡さず、実際の値を取得して待つ。

### 検証用のデータ

検証用の動画、プロファイル、一時データは、Gitの対象から外した `tmp` に作る。実機での導入記録、個人の設定、画面の画像は配布しない。

---
