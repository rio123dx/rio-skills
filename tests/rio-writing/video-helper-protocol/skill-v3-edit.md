# 通信契約 v1

この文書は、Rio Video Helper のChrome拡張と、Goで書いた補助アプリの間でやり取りするメッセージの決まりを定める。両者は Chrome Native Messaging の標準入出力を通じて、要求、返信、ジョブのイベントをJSONでやり取りする。拡張と補助アプリの間のやり取りを直す開発者が、コードを読む前に読むことを想定している。

## 全体の構成

通信に関わるのは、Chrome拡張と、Native Messaging の host として動く補助アプリである。補助アプリは解析（`probe`）、ダウンロード、変換を受け持ち、yt-dlp、ffmpeg、ffprobe などのツールを子プロセスとして動かす。

補助アプリの中で、Goのコアは Native Messaging に依存しない。将来の連携では、`Service.Execute` を別のローカルなトランスポートに接続できる。Windows のGUIとツールの起動は、別のアダプターが受け持つ。

## 接続とフレーム

拡張と補助アプリは、Chrome Native Messaging の標準入出力でつながる。補助アプリの host名は `com.rio.vdh_clone` で、拡張のIDは `pgmnaehofaeipikjoeeoammkfggdcflg` に固定している。

1つのフレームは、4バイトの長さと、それに続くJSONからなる。長さは、JSONをUTF-8で表したときのバイト数で、リトルエンディアンで書く。文字数ではなく、バイト数である。

標準出力にはログを混ぜない。

開発とローカルでの連携のために、`coapp.exe --stdio` も同じフレームの決まりを公開する。ネットワークへAPIを公開する処理は含まない。

## メッセージの形式

メッセージは `kind` によって要求、返信、イベントに分かれ、どれも `v: 1` を持つ。返信は、成功と失敗を `ok` で区別する。

| メッセージ | 形 |
|---|---|
| 要求 | `{ "v": 1, "kind": "req", "id": "unique-id", "method": "ping", "params": {} }` |
| 成功の返信 | `{v:1,kind:"res",id,ok:true,result}` |
| 失敗の返信 | `{v:1,kind:"res",id,ok:false,error:{code:"E_OPERATION",message,retryable:true}}` |
| ジョブのイベント | `{v:1,kind:"evt",event:"job",data:Job}` |

- 要求の `id` は、呼び出す側がUUIDで発行する。
- 各要求には、それぞれ独立して返信する。
- ジョブのイベントは、要求と要求の間に届く。

## メソッドの一覧

`method` に指定できる名前と、それぞれの params と result、決まりを次に示す。

| method | params と result | 決まり |
|---|---|---|
| `hello` | `protocol`、`coappVersion`、`tools`、`capabilities`、`config` | |
| `ping` | UTCのエポックミリ秒 | |
| `probe` | params：`url`、`http`、`languages`。result：`Media` | 90秒まで。接続が終わると取り消す |
| `download` | params：`DownloadParams`。result：`queued` の `Job` | 以後は `job` イベントが届く |
| `convert` | params：`jobId`、`inputPath`、`to`、`output`。result：`queued` の `Job` | |
| `cancel` | `jobId`、`mode`（`"abort"` または `"stop"`） | ライブ配信を `"stop"` で止めると、出力を確定させる |
| `listJobs` | `jobs` | 前回から未完了の処理は `interrupted` になる |
| `setConfig` | `saveDir`（絶対パス）、`maxConcurrent`（1〜16、既定は6） | |
| `setPlugins` | `schemaVersion`（1）、`providers` | yt-dlp エンジンのサイトを登録する |
| `toolsInfo` | 同梱物ごとの `found`、`version`、`source` | |
| `pickFolder` | Windows のGUIで選び、`path` と `canceled` を返す | |
| `openFile`、`openFolder` | params：`path` | OSで開く |
| `diagnostics` | `version`、`protocol`、`tools`、`jobs`、`transport` | 認証値を含めない |

## ジョブの状態

ジョブの状態は、次の順に移る。`postprocessing` は必要な場合だけ通る。

`queued` → `running` → `postprocessing` → `done`、`error`、`canceled`、`interrupted` のどれか

ライブ配信を止めている間は `stopping` になる。

`percent` が100になっただけでは完了とせず、出力を ffprobe で検査してから `done` にする。

## 音声の抽出

`Variant.keepAudioStreams` は、音声を落とさずに抽出するための契約である。HLSなどで、音声が外部のグループに分かれ、CODECS の記載が省かれていると、yt-dlp の codec の判定が不完全なために音声が落ちる。この契約では、選択したURLを解決し、ffmpeg に映像と音声を明示的に map して結合する。

## 大きさの上限

補助アプリが受け取るメッセージは8MiBまで、送り出すメッセージは1,000,000バイト以下にする。

いまはチャンク通信を実装しておらず、送るデータは次のように抑えている。

- `probe` の結果は、画質、言語、字幕などに縮約する。
- ジョブ台帳は500件までにする。
- 大量の生の `formats` は、イベント、履歴、診断に出さない。

将来、大きな連携データを扱うときは、別の版でチャンクまたはストリームによる通信を追加する。

## 認証情報と子プロセスの扱い

`http.cookies` と `http.headers` は、ブラウザから対象サイトの値を渡す。補助アプリは、これらを処理中のメモリと一時Cookieファイルだけに保持する。Netscape 形式のCookieファイルは、ジョブまたは解析が終わったときに除去する。

CookieとHTTPの認証ヘッダーは、イベント、履歴、診断に出さない。

ツールの引数は、シェルを介さずに渡す。子プロセスは Windows の Job Object で所有し、取り消したときや補助アプリが終了したときに残らないようにする。

## 型の原本と試験

型の原本は、拡張側の `extension/src/shared/model.ts` と、補助アプリ側の `coapp/internal/model/model.go` である。

試験には次のものがある。

- fixture：`fixtures/protocol.json`
- `internal/protocol/protocol_test.go`：日本語を含むときのバイト長と、空のフレーム、巨大なフレーム、途中で切れた（truncated）フレームを検証する。

---

## 構成の変更

- 原文の1段落目を、「全体の構成」（別アダプター）と「接続とフレーム」（トランスポート、host名、拡張ID、フレーム、標準出力）に分けた。末尾近くにあった Goコアと `Service.Execute` の話は「全体の構成」へ、`coapp.exe --stdio` とネットワーク非公開は「接続とフレーム」へ移した。
- 要求のJSON例と、返信・失敗・イベントの略記を、1つの表にまとめて「メッセージの形式」に置いた。
- 上限、チャンク未実装、縮約、台帳500件、将来のチャンク追加を「大きさの上限」にまとめた。原文で Cookie と同じ文にあった「生の formats を出さない」はここへ、Cookie・認証ヘッダーの扱いは「認証情報と子プロセスの扱い」へ分けた。
- ジョブ状態、`stopping`、`percent=100` の扱いを「ジョブの状態」に、`keepAudioStreams` を「音声の抽出」に独立させた。
- 消したもの：なし。未決・将来のまま残したもの：大きな連携データ向けのチャンクまたはストリーム（別の版で追加）、`Service.Execute` の別トランスポートへの接続。
