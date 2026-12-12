# 通信契約 v1

この文書は、Rio Video Helper のChrome拡張と、Goで書いた補助アプリ（`coapp`）の間の通信契約 v1 を定める。補助アプリは Chrome Native Messaging の host として動くため、以下では host と呼ぶ。host は拡張からの要求を受けて応答を返し、ジョブについてはイベントを送る。

読む順は次のとおり。

1. 通信路：何を通じて、どの名前でつながるか
2. フレームとメッセージ：1件のメッセージの形
3. 操作の一覧：要求できる method
4. ジョブの状態：ジョブがどう移り、いつ完了とするか
5. 音声ストリームの保持：`Variant.keepAudioStreams` の決まり
6. 大きさの上限
7. 認証情報と外部ツールの扱い
8. 型の原本と試験

## 通信路

拡張と host は、Chrome Native Messaging の標準入出力でやり取りする。

- host名：`com.rio.vdh_clone`
- 拡張ID（固定）：`pgmnaehofaeipikjoeeoammkfggdcflg`

標準出力（stdout）には、ログを混ぜない。

WindowsのGUIと、ツールの起動は、別のアダプターが受け持つ。

GoのコアはNative Messagingに依存しない。開発とローカルでの連携のために、`coapp.exe --stdio` が同じフレームの契約を公開する。将来の連携では、`Service.Execute` を別のローカルのトランスポートに接続できる。ネットワークへAPIを公開する処理は含まない。

## フレームとメッセージの形式

### フレーム

1つのフレームは、4バイトの長さと、それに続くJSONからなる。長さはリトルエンディアンで、JSONの **UTF-8でのバイト数** を表す。

### 要求

要求の `id` は、呼び出す側がUUIDを発行する。

```json
{ "v": 1, "kind": "req", "id": "unique-id", "method": "ping", "params": {} }
```

### 応答

要求ごとに、独立した応答を1件返す。成功したときは `ok` が `true` になり、`result` を返す。

```
{ v: 1, kind: "res", id, ok: true, result }
```

失敗したときは `ok` が `false` になり、`error` を返す。

```
{
  v: 1, kind: "res", id, ok: false,
  error: { code: "E_OPERATION", message, retryable: true }
}
```

### イベント

ジョブのイベントは、要求の合間に届く。`data` にはジョブ（`Job`）が入る。

```
{ v: 1, kind: "evt", event: "job", data: Job }
```

## 操作の一覧

要求の `method` に指定できる操作は、次の表のとおり。2列目の「→」の左は `params`、右は `result` を表す。`Media`、`Job`、`DownloadParams` は型の名前である。

| method | params → result | 決まり |
|---|---|---|
| `hello` | `protocol`、`coappVersion`、`tools`、`capabilities`、`config` | |
| `ping` | UTCのエポックミリ秒 | |
| `probe` | `url`、`http`、`languages` → `Media` | 時間の上限は90秒。接続が終わると取り消す |
| `download` | `DownloadParams` → queued の `Job` | 以後は `job` イベントが届く |
| `convert` | `jobId`、`inputPath`、`to`、`output` → queued の `Job` | |
| `cancel` | `jobId`、`mode`（`"abort"` または `"stop"`） | ライブの `stop` は、出力を確定させる |
| `listJobs` | `jobs` | |
| `setConfig` | `saveDir`、`maxConcurrent` | `saveDir` は絶対パス。`maxConcurrent` は1～16で、既定は6 |
| `setPlugins` | `schemaVersion: 1`、`providers` | yt-dlpエンジンのサイトを登録する |
| `toolsInfo` | 同梱物ごとの `found`、`version`、`source` | |
| `pickFolder` | → `path`、`canceled` | WindowsのGUIを使う |
| `openFile`、`openFolder` | `path` | OSで開く |
| `diagnostics` | `version`、`protocol`、`tools`、`jobs`、`transport` | 認証値を含めない |

## ジョブの状態

ジョブは、次の順に状態を移る。

```
queued → running → postprocessing（必要な場合だけ）→ done、error、canceled、interrupted のどれか
```

- ライブを停止している間は `stopping` になる。
- `percent` が100になっただけでは完了としない。出力をffprobeで検査してから `done` にする。
- 前回の未完了の処理は、`listJobs` で `interrupted` として返る。

## 音声ストリームの保持

`Variant.keepAudioStreams` は、yt-dlpのcodec判定が不完全なために音声が落ちるのを防ぐ、抽出の契約である。対象は、音声が外部のグループになっていて、CODECSを省略したHLSなどである。

選択したURLを解決し、ffmpegへ映像と音声を明示的にmapして結合する。

## 大きさの上限

- hostの入力の上限：8MiB
- 出力の上限：1,000,000バイト以下

いまはチャンク通信を実装しておらず、`probe` の結果を画質、言語、字幕などへ縮約し、ジョブ台帳を500件までに制限している。大量の生の `formats` は、イベント、履歴、診断へ出さない。

将来、大きな連携データを扱うときは、別の版でチャンクまたはストリームの通信を追加する。

## 認証情報と外部ツールの扱い

### Cookieとヘッダー

`http.cookies` と `http.headers` は、ブラウザから対象のサイトの分を渡す。host はこれを、処理中のメモリと一時Cookieファイルにだけ保持する。Netscape形式のCookieファイルは、ジョブまたは解析が終わったときに除去する。

CookieとHTTPの認証ヘッダーは、イベント、履歴、診断へ出さない。

### 外部ツールの起動

ツールの引数は、シェルを介さずに渡す。子プロセスはWindowsのJob Objectで所有し、取り消したときとhostが終了したときに、残さない。

## 型の原本と試験

型の原本は次の2つである。

- `extension/src/shared/model.ts`
- `coapp/internal/model/model.go`

試験の資料は次のとおり。

- fixture：`fixtures/protocol.json`
- 日本語のバイト長と、空・巨大・途中で切れた（truncated）フレームの検証：`internal/protocol/protocol_test.go`

---
