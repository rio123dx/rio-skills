# 実装・拡張・保守

## 責務

- extension/detectors：ページURL、network Content-Type/拡張子、DOM video/audio/sourceを観測。タブ/ページと候補を結び、断片・Rangeを整理する。
- extension/background：候補/設定/ジョブ/履歴、CookieとRefererの収集、Go通信。認証値はUIと履歴へ渡さない。
- extension/sidepanel：Preactで一覧・設定・履歴・ヘルプ。参考画像を基準に配置した製品UI。
- coapp/internal/core：キュー、最大同時数、取消/停止、保存・変換・出力検査。サイト固有の分岐をUIへ入れない。
- coapp/internal/plugins：解析とFormatSelectorの作成、追加サイト登録。yt-dlp公式バイナリのextractorを利用。
- coapp/internal/tools：同梱実行ファイル、引数、Cookie一時ファイル、ffprobe。
- coapp/internal/protocol、winutil、install：通信/Windows API/配布・登録・版切替のアダプター。

## Smartnaming

TOML：`max_length`,`template`,`[[rule]]` の `url`,`max_length`,`template`,`directory`,`selector`,`force_doc_title`,`replace=[{from,to}]` を取り込む。最初に一致するルールが優先。ホスト名はサブドメインも対象、URL指定はprefix一致。置換はJavaScriptの正規表現。%title/%hostname/%selector、追加の{uploader}/{quality}/{date}等を展開する。

現在の互換差：コメント・空行・書式は再書出時に保持しない。未知のTOML項目は黙って捨てず読込エラー。UIの旧replaceFrom/Toは追加の単一置換、TOMLのreplace配列は順番どおり保持する。Windowsのファイル名禁則・予約名・実保存時150文字上限を適用する。同名は番号を付け、排他的な予約ファイルで同時実行時も競合を防ぐ。

## 言語・形式

音声はオリジナル優先時にはyt-dlpのextractorによるlanguage_preferenceを利用する。任意言語を優先する場合は並び順にformat fallbackを作り、2文字/3文字コード（ja/jpn、en/eng等）を扱う。字幕は別ファイル保存と埋め込み、指定言語、自動字幕を選択できる。

コンテナ変更はremux、MP3/M4A/OPUSは音声抽出、履歴のMP4変換はH.264/AACへの再エンコード、MKVはcodec copy。出力はffprobeを通す。メタデータの保護情報を表示できるが、それだけで独自のサイト禁止や保存禁止を作らない。実際の処理に失敗した場合は具体的なエラーを表示する。

## プラグイン

`examples/fixture-plugin.json` を設定の「サイトプラグイン」で読み込む。schemaVersion=1。providersにid/name/hosts/pathPrefix/badge/engineを指定し、engineはyt-dlp。検出はパスprefix、抽出登録は対象ホストを扱う。名前・バッジ以外にUI部品の追加を要さず、共通のprobe/download/queue/historyを利用する。現時点のJSONプラグインは既存のyt-dlp抽出器を登録する仕組み。独自アルゴリズムはGoのExtractor実装/yt-dlp側の開発として追加する。

## 配布・更新

Go/Nodeはビルド時のみ。Windows x64セットアップはHKCUのChrome/Edge NativeMessagingHostsに登録。管理者権限は不要。ランタイムはSHA-256を照合してからコピーし、版別フォルダと共通データを分離する。更新はローカル配布物から行う。rollbackは補助アプリへの参照と拡張ファイルの両方を戻す。

ブラウザを完全終了すると未完了ジョブを中断する。パネル閉鎖ではbackgroundのNative Messaging接続を保つ。自動配布サーバー/署名/ストア公開は今回構築していない。認証付きの実サイト・新規PC・大きなライブ長時間利用は追加の受入確認が必要。

## 検証・再現

`npm run typecheck` / `npm test` / coapp内の `go test ./...`、`go vet ./...`。実拡張：`verify-browser.mjs`（YouTube動画）、`verify-sites.mjs`（YouTube音声/ニコニコ）、`verify-formats.mjs`（Cookie/形式/字幕/言語/命名/キュー/パネル/変換/ライブ）、`verify-dash-live.mjs`、`verify-install.mjs`、`verify-ui.mjs`（320/460/600px、日本語長文と明暗）。

Playwrightは同梱Chromiumへテスト用プロファイルで拡張を読み込む。同じ版のunpacked extensionがプロファイル内で古いservice workerを再利用する場合があるため、検証は新しいプロファイルを使う。H.264再生はインストール済みChromeで別途確認する。非同期storageの完了はPromiseをwaitForFunctionの真偽判定に渡さず、実値を取得して待つ。

検証用動画・プロファイル・一時データはGit除外のtmpに作成する。実機の導入記録・個人設定・画面画像は配布しない。受入状況はdocs/verification/acceptance.mdを参照する。ヘッドレス検証は通常Windows/Chromeでの導入成功の証拠にしない。
