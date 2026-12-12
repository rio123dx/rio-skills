# 通信契約 v1

この文書は、Rio Video Helper の Chrome拡張と、Go の補助アプリ（coapp）のあいだでやり取りするメッセージの取り決め（版1）を定める。拡張は Chrome Native Messaging で補助アプリに要求を送り、補助アプリは要求ごとの応答と、ジョブのイベントを返す。拡張と補助アプリのやり取りを直す開発者が、コードを読む前に読むことを想定している。

## 1 全体の構成

通信に関わる部品は、Chrome拡張、補助アプリ、補助アプリの中核にあたる Goコアである。

| 部品 | 役割 |
|---|---|
| Chrome拡張 | 補助アプリへ要求を送り、応答とイベントを受け取る |
| 補助アプリ（coapp） | Native Messaging の host として要求を受けて処理し、応答とイベントを返す |
| Goコア | 補助アプリの中核。Native Messaging には依存しない |

Windows の GUI と、ツールの起動は、別のアダプターが受け持つ。

## 2 トランスポートとフレーム

拡張と補助アプリは、Chrome Native Messaging の標準入出力でメッセージをやり取りする。

- host名：`com.rio.vdh_clone`
- 拡張ID（固定）：`pgmnaehofaeipikjoeeoammkfggdcflg`

1つのフレームは、4バイトのリトルエンディアンで表した長さと、それに続く JSON からなる。長さは **UTF-8 のバイト数** で表す。標準出力にはログを混ぜない。

Native Messaging のほかに、開発やローカルでの連携のために、`coapp.exe --stdio` が同じフレームの取り決めを公開する。将来の連携では、`Service.Execute` を別のローカルのトランスポートに接続できる。ネットワークへ API を公開する処理は含まない。

## 3 メッセージの形式

メッセージは、要求（`kind` が `"req"`）、応答（`"res"`）、イベント（`"evt"`）の3種類である。応答は要求ごとに独立して返し、ジョブのイベントは要求と要求のあいだに届く。

要求の `id` は、呼び出す側が UUID で発行する。

要求：

```json
{ "v": 1, "kind": "req", "id": "unique-id", "method": "ping", "params": {} }
```

成功したときの応答：

```
{ v: 1, kind: "res", id, ok: true, result }
```

失敗したときの応答：

```
{
  v: 1, kind: "res", id, ok: false,
  error: { code: "E_OPERATION", message, retryable: true }
}
```

ジョブのイベント：

```
{ v: 1, kind: "evt", event: "job", data: Job }
```

型の原本は、`extension/src/shared/model.ts` と `coapp/internal/model/model.go` である。

## 4 操作の一覧

要求の `method` に指定する操作と、`params` や `result` に入る値は次のとおりである。

| method | params と result | 決まり |
|---|---|---|
| `hello` | `protocol`、`coappVersion`、`tools`、`capabilities`、`config` | |
| `ping` | UTC のエポックミリ秒 | |
| `probe` | `url`、`http`、`languages` を受け、`Media` を返す | 最大90秒。接続が終わると取り消す |
| `download` | `DownloadParams` を受け、queued の `Job` を返す | その後は `job` イベントが届く |
| `convert` | `jobId`、`inputPath`、`to`、`output` を受け、queued の `Job` を返す | |
| `cancel` | `jobId`、`mode`（`"abort"` または `"stop"`） | ライブを `"stop"` で止めると、出力を確定する |
| `listJobs` | `jobs` | |
| `setConfig` | `saveDir`（絶対パス）、`maxConcurrent`（1～16、既定は6） | |
| `setPlugins` | `schemaVersion: 1`、`providers` | yt-dlp エンジンのサイトを登録する |
| `toolsInfo` | 同梱物ごとの `found`、`version`、`source` | |
| `pickFolder` | `path`、`canceled` | Windows の GUI を使う |
| `openFile`、`openFolder` | `path` を受ける | OS で開く |
| `diagnostics` | `version`、`protocol`、`tools`、`jobs`、`transport` | 認証値を含めない |

## 5 ジョブの状態

ジョブは queued から running へ進み、必要な場合は postprocessing を経て、done、error、canceled、interrupted のどれかになる。

- ライブの停止中は stopping になる。
- `listJobs` では、前回の未完了の処理が interrupted になる。
- `percent` が 100 になっただけでは完了として扱わない。出力を ffprobe で検査してから done にする。

## 6 音声を落とさない抽出（`Variant.keepAudioStreams`）

`Variant.keepAudioStreams` は、yt-dlp の不完全な codec の判定によって音声が落ちるのを防ぐための、抽出の取り決めである。対象は、音声が外部のグループになっていて CODECS を省いた HLS などである。

この取り決めでは、選んだ URL を解決し、ffmpeg に video と audio を明示的に map して結合する。

## 7 大きさの上限

補助アプリの入力と出力、ジョブ台帳には、次の上限がある。

- 入力：8 MiB まで
- 出力：1,000,000 バイト以下
- ジョブ台帳：500件まで

いまはチャンク通信を実装していない。`probe` の結果は、画質、言語、字幕などに縮約する。大量の生の `formats` は、イベント、履歴、診断に出さない。

将来、大きな連携データのために、別の版でチャンクやストリームを追加する。

## 8 認証情報の扱い

`http.cookies` と `http.headers` は、ブラウザの対象サイトから渡す。補助アプリはこれらを、処理中のメモリと一時的な Cookie ファイルだけに持つ。

- Netscape 形式の Cookie ファイルは、ジョブまたは解析が終わったときに消す。
- Cookie と HTTP の認証ヘッダーは、イベント、履歴、診断に出さない。

## 9 外部ツールの起動

ツールの引数は、シェルを介さずに渡す。子プロセスは Windows の Job Object で所有し、取り消したときや補助アプリが終わったときに残さない。

## 10 試験

試験用のデータ（fixture）は `fixtures/protocol.json` にある。日本語のバイト長と、空のフレーム、巨大なフレーム、途中で切れたフレーム（truncated）の検証は、`internal/protocol/protocol_test.go` にある。

---

## 構成の変更

- モード：引き直す。原文は見出しが表題だけで、転送方式と部品の分担、大きさの上限と秘匿の扱い、型の原本とジョブの状態が同じ段落に混ざり、秘匿の扱いとジョブの話題が複数の段落と表に散っていたため。通信・API仕様の分け方を出発点にし、原文の段落の順番はおおむね保った。
- 対応：第1段落 → 1（別アダプター）・2（トランスポート、host名、拡張ID、フレーム）。要求の例と応答・失敗・イベントの段落 → 3。上限の段落 → 7（上限、チャンク、`probe` の縮約、ジョブ台帳、生の `formats`、将来の版）と 8（Cookie、認証ヘッダー）。操作の表 → 4（`listJobs` の interrupted は 5）。型の原本 → 3、ジョブの状態 → 5。`keepAudioStreams` → 6。Cookie と子プロセスの段落 → 8・9。Goコアと別のトランスポートの段落 → 1・2。fixture と試験 → 10。
- 消したもの：なし。
- 予定のまま残したもの：別の版でのチャンクやストリームの追加、`Service.Execute` を別のローカルのトランスポートに接続する連携。
