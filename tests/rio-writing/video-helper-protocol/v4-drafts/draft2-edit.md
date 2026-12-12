# Rio Video Helper 通信契約 v1

この文書は、Rio Video Helper の Chrome拡張と、Goの補助アプリ（Native Messaging の host。以下 host）の間のやり取りを定める、通信契約の第1版である。両者は Chrome Native Messaging の標準入出力を通じて、長さつきの JSON で、要求、応答、ジョブのイベントを送り合う。拡張と host の間のやり取りを直す開発者が、コードを読む前に読むことを想定している。

## 1 トランスポートとフレーム

Chrome拡張と host は、Chrome Native Messaging の標準入出力でメッセージをやり取りする。メッセージ1件は、長さを表す4バイトのリトルエンディアンの値と、その後に続く JSON からなる。長さは、JSON を UTF-8 にしたときのバイト数で表す。

- host名：`com.rio.vdh_clone`
- 拡張ID（固定）：`pgmnaehofaeipikjoeeoammkfggdcflg`

標準出力（stdout）には、ログを混ぜない。

WindowsのGUIとツールの起動は、別のアダプターが受け持つ。

### Native Messaging 以外からの利用

Goコアは Native Messaging に依存しない。開発やローカルでの連携のために、`coapp.exe --stdio` が同じフレームの契約を公開している。将来の連携では、`Service.Execute` を別のローカルのトランスポートにつなぐことができる。

ネットワークへ API を公開する処理は含まない。

## 2 メッセージの形式

メッセージは、要求（`kind: "req"`）、応答（`kind: "res"`）、イベント（`kind: "evt"`）の3種類で、どれも `v: 1` を持つ。各要求には、それぞれ独立して応答が返る。ジョブのイベントは、要求と要求の間に届く。

要求の `id` は、呼び出し側が UUID で発行する。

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
  v: 1,
  kind: "res",
  id,
  ok: false,
  error: { code: "E_OPERATION", message, retryable: true }
}
```

イベント：

```
{ v: 1, kind: "evt", event: "job", data: Job }
```

## 3 操作の一覧

要求の `method` に入る操作と、それぞれで渡すもの、返すものは次のとおりである。

| method | 渡すものと返すもの | 補足 |
|---|---|---|
| `hello` | `protocol`、`coappVersion`、`tools`、`capabilities`、`config` | |
| `ping` | UTC のエポックミリ秒 | |
| `probe` | `url`、`http`、`languages` を渡し、`Media` を返す | 90秒。接続が終わると取り消す |
| `download` | `DownloadParams` を渡し、`queued` の `Job` を返す | 以降は `job` イベントが届く |
| `convert` | `jobId`、`inputPath`、`to`、`output` を渡し、`queued` の `Job` を返す | |
| `cancel` | `jobId`、`mode`（`"abort"` または `"stop"`）を渡す | ライブの `stop` では、出力を確定する |
| `listJobs` | `jobs` | 前回の未完了の処理は `interrupted` になる |
| `setConfig` | `saveDir`（絶対パス）、`maxConcurrent`（1～16、既定は6） | |
| `setPlugins` | `schemaVersion: 1`、`providers` | yt-dlp エンジンのサイト登録に使う |
| `toolsInfo` | 各同梱物の `found`、`version`、`source` | |
| `pickFolder` | Windows の GUI を使い、`path`、`canceled` を返す | |
| `openFile`、`openFolder` | `path` を渡すと、OS で開く | |
| `diagnostics` | `version`、`protocol`、`tools`、`jobs`、`transport` | 認証値を含めない |

### 音声の結合（`Variant.keepAudioStreams`）

`Variant.keepAudioStreams` は、HLS などで音声が外部のグループに分かれ、CODECS が省略されているときに、yt-dlp の不完全なコーデック判定によって音声を落とさないための抽出契約である。選択した URL を解決し、ffmpeg に video と audio を明示的に map して結合する。

## 4 ジョブの状態

`download` と `convert` は、ジョブを `queued` の状態で返す。ジョブは `queued`、`running`、`postprocessing`（必要な場合）の順に進み、`done`、`error`、`canceled`、`interrupted` のどれかになる。

- ライブの停止中は `stopping` になる。
- `percent` が100になっただけでは完了とせず、出力を ffprobe で検査してから `done` にする。

## 5 メッセージの大きさの上限

host の入力と出力には、次の上限がある。

- 入力：8MiB まで
- 出力：1,000,000バイト以下

現在はチャンク通信を実装していない。`probe` の結果は画質、言語、字幕などに縮約し、ジョブ台帳は500件に制限している。大量の生の formats は、イベント、履歴、診断に出さない。

将来、大きな連携データには、別の版でチャンクやストリームによる通信を追加する。

## 6 認証情報と子プロセスの扱い

`http.cookies` と `http.headers` は、ブラウザの対象サイトから渡し、処理中のメモリと一時Cookieファイルだけに保持する。Netscape Cookieファイルは、ジョブや解析が終わったときに取り除く。Cookie と HTTP の認証ヘッダは、イベント、履歴、診断に出さない。

ツールの引数は、shell を介さずに渡す。子プロセスは Windows の Job Object で所有し、取消のときや host が終わったときに残さない。

## 7 型の原本と試験

型の原本と、通信の試験は次の場所にある。

- 型の原本：`extension/src/shared/model.ts`、`coapp/internal/model/model.go`
- fixture：`fixtures/protocol.json`
- フレームの検証：`internal/protocol/protocol_test.go`。日本語を含むときのバイト長と、空のフレーム、巨大なフレーム、途中で切れた（truncated）フレームを確かめる。

---

## 構成の変更

- モード：引き直す。原文は見出しの無い段落の並びで、何と何のやり取りかを言う前にフレームの細かい値から始まり、ジョブや probe の説明より前に、ジョブ台帳や probe の縮約が出ていたため（順番の破綻）。認証情報の扱いも、上限の段落、メソッド表、Cookieの段落に散っていた。
- 原文の段落の行き先：第1段落（トランスポート）→ 1章。要求の例と第3段落（応答、失敗、イベント）→ 2章。メソッド表 → 3章。`keepAudioStreams` の段落 → 3章の小節。型の原本とジョブ状態の段落 → 型の原本は7章、ジョブ状態は4章。第4段落（上限）→ 5章（Cookie と認証ヘッダの件は6章）。Cookie と子プロセスの段落 → 6章。Goコアと `--stdio` の段落 → 1章の小節。fixture の段落 → 7章。
- 冒頭に、文書の対象と想定読者を書いた段落を足した。
- 消したもの：なし。
- 未実装・将来の予定として残したもの：チャンク通信（現在は未実装、別の版で追加）、`Service.Execute` を別のローカルトランスポートにつなぐこと。
