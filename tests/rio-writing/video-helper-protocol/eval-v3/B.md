# 通信契約 v1

この文書は、Chrome拡張とGoの補助アプリ（coapp。Native Messagingのhost）の間でやり取りするメッセージの約束事をまとめたものです。型の定義そのものはコードにあります（「5. 型とジョブの状態」を参照）。

## 1. トランスポート

- **方式**：Chrome Native Messaging。標準入出力でやり取りする。
- **フレーム**：先頭4バイトの長さ＋JSON本体。長さはlittle-endianで、**JSONをUTF-8にしたときのバイト数**を表す（文字数ではない）。
- **host名**：`com.rio.vdh_clone`
- **拡張ID（固定）**：`pgmnaehofaeipikjoeeoammkfggdcflg`
- **stdoutにログを混ぜない**。stdoutはフレーム専用なので、ログが混ざると通信が壊れる。
- Windows GUIの表示やツールの起動は、別のアダプターが担う。

## 2. メッセージの形

メッセージは要求（`req`）、応答（`res`）、イベント（`evt`）の3種類です。どれも `v: 1` を持ちます。

**要求**

```json
{ "v": 1, "kind": "req", "id": "unique-id", "method": "ping", "params": {} }
```

`id` は呼び出し側がUUIDで発行します。

**応答（成功）**

```json
{ "v": 1, "kind": "res", "id": "…", "ok": true, "result": … }
```

**応答（失敗）**

```json
{ "v": 1, "kind": "res", "id": "…", "ok": false,
  "error": { "code": "E_OPERATION", "message": "…", "retryable": true } }
```

**イベント**

```json
{ "v": 1, "kind": "evt", "event": "job", "data": Job }
```

やり取りの順序：

- 要求には1件ずつ独立して応答が返る。
- ジョブイベントは要求と要求の間に届く。受信側は、応答とイベントが混在して届く前提で処理する。

## 3. サイズ上限と、大きなデータの扱い

| 向き | 上限 |
| --- | --- |
| hostへの入力 | 8 MiB |
| hostからの出力 | 1,000,000 byte 以下 |

現在はチャンク通信を実装していません。そのため、出力を上限内に収めるために次のようにしています。

- probeの結果は、画質・言語・字幕などに縮約して返す。
- ジョブ台帳は500件までに制限する。
- 大量の生のformats、Cookie、HTTP認証ヘッダーは、イベント・履歴・診断に出さない。

将来、大きな連携データを扱う必要が出たら、別の版でチャンク／ストリーム通信を追加する予定です。

## 4. メソッド一覧

「→」の左が `params`、右が `result` です。「→」の無い行は、各フィールドが `params` と `result` のどちらに属するかを型定義で確認してください。

| method | params → result | 補足 |
| --- | --- | --- |
| `hello` | protocol / coappVersion / tools / capabilities / config | |
| `ping` | UTC epochミリ秒 | |
| `probe` | url / http / languages → Media | 90秒でタイムアウト。接続が終了すると取り消される |
| `download` | DownloadParams → queued状態のJob | 以後の進捗は `job` イベントで届く |
| `convert` | jobId, inputPath, to, output → queued状態のJob | |
| `cancel` | jobId, mode（`"abort"` または `"stop"`） | ライブ配信を `stop` すると、そこまでの出力が確定する |
| `listJobs` | jobs | 前回起動時に未完了だった処理は `interrupted` になる |
| `setConfig` | saveDir（絶対パス）, maxConcurrent（1〜16、既定値6） | |
| `setPlugins` | schemaVersion: 1, providers | yt-dlpエンジンにサイトを登録する |
| `toolsInfo` | 同梱ツールごとの found / version / source | |
| `pickFolder` | （Windows GUIでフォルダを選ぶ）→ path, canceled | |
| `openFile` / `openFolder` | path → OSで開く | |
| `diagnostics` | version / protocol / tools / jobs / transport | 認証値は含めない |

## 5. 型とジョブの状態

型の原本は次の2ファイルです。

- `extension/src/shared/model.ts`（拡張側）
- `coapp/internal/model/model.go`（Go側）

ジョブの状態は次のように遷移します。

```
queued → running → postprocessing（必要な場合のみ）→ done / error / canceled / interrupted
```

- ライブ配信を停止している間は `stopping` になる。
- `percent` が100になっただけでは完了扱いにしない。出力ファイルをffprobeで検査してから `done` にする。

## 6. 音声を落とさないための `Variant.keepAudioStreams`

HLSなどでは、音声が外部グループに分かれ、`CODECS` が省略されていることがあります。このときyt-dlpのcodec判定は不完全で、音声が落ちてしまいます。

`Variant.keepAudioStreams` は、これを防ぐための抽出側の約束です。選択したURLを解決し、ffmpegにvideoとaudioを明示的にmapして結合します。

## 7. 認証情報と子プロセスの扱い

**Cookie・ヘッダー**

- `http.cookies` と `http.headers` は、ブラウザで開いている対象サイトから渡す。
- 保持するのは、処理中のメモリと一時Cookieファイルだけ。
- Netscape形式の一時Cookieファイルは、ジョブまたは解析が終わった時点で削除する。

**ツールの起動**

- ツールへの引数はshellを介さずに渡す。
- 子プロセスはWindows Job Objectで所有し、取消時やhost終了時に残らないようにする。

## 8. 構成と将来の拡張

- GoのコアはNative Messagingに依存していない。将来の連携では、`Service.Execute` を別のローカルトランスポートにつなげられる。
- 開発やローカル連携のために、`coapp.exe --stdio` が同じフレーム形式を公開している。
- ネットワークにAPIを公開する処理は含まない。

## 9. テスト

- fixture：`fixtures/protocol.json`
- 日本語を含むときのバイト長、空フレーム・巨大フレーム・途中で切れた（truncated）フレームの検証：`internal/protocol/protocol_test.go`
