# 通信契約 v1

この文書は、Rio Video Helper のChrome拡張と、Goの補助アプリ（coapp）の間でやり取りするメッセージの決まりの第1版を定める。拡張とcoappは、Chrome Native Messaging の標準入出力を通じて、要求、応答、ジョブのイベントの3種類のJSONメッセージをやり取りする。coappは Native Messaging の host にあたるため、この文書では host とも書く。

保守や機能追加を担当する開発者が、コードを読む前に、やり取りの形式、メソッド、制限、安全上の扱いをつかむための文書である。

## 1 伝送とフレーム

拡張とcoappは、Chrome Native Messaging の標準入出力でメッセージを送り合う。各メッセージは、4バイトのリトルエンディアンで表した長さの後に、JSONを続けたフレームで送る。長さは、JSONの **UTF-8でのバイト数** である。

- host名：`com.rio.vdh_clone`
- 拡張ID（固定）：`pgmnaehofaeipikjoeeoammkfggdcflg`

標準出力にはログを混ぜない。

## 2 メッセージの形式

メッセージは `kind` によって、要求（`req`）、応答（`res`）、イベント（`evt`）に分かれる。どれも `v: 1` を持つ。

要求は次の形で送る。`id` は、呼び出す側がUUIDで発行する。

```json
{ "v": 1, "kind": "req", "id": "unique-id", "method": "ping", "params": {} }
```

応答は、要求ごとに独立して返る。成功したときの応答：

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

イベントは次の形で届く。job イベントは、要求と要求の間に届く。

```
{ v: 1, kind: "evt", event: "job", data: Job }
```

## 3 サイズの上限

hostが受け取る入力と、hostが出す出力には、次の上限がある。

- 入力の上限：8MiB
- 出力：1,000,000バイト以下

現在はチャンク通信を実装しておらず、probe の結果を画質、言語、字幕などに縮約し、ジョブ台帳を500件までに制限している。大量の生の formats は、イベント、履歴、診断に出さない。

将来の大きな連携データには、別の版でチャンクまたはストリームを追加する。

## 4 メソッドの一覧

要求の `method` と、その params と result は次の通り。

| method | params と result |
|---|---|
| `hello` | `protocol`、`coappVersion`、`tools`、`capabilities`、`config` |
| `ping` | UTCのエポックミリ秒 |
| `probe` | `url`、`http`、`languages` を受け取り、`Media` を返す。90秒経つか、接続が終わると取り消す |
| `download` | `DownloadParams` を受け取り、queued の `Job` を返す。その後は job イベントが届く |
| `convert` | `jobId`、`inputPath`、`to`、`output` を受け取り、queued の `Job` を返す |
| `cancel` | `jobId` と `mode`（`"abort"` または `"stop"`）。ライブの stop では、出力を確定する |
| `listJobs` | `jobs`。前回の未完了の処理は interrupted になる |
| `setConfig` | `saveDir`（絶対パス）と `maxConcurrent`（1〜16、既定は6） |
| `setPlugins` | `schemaVersion`（1）と `providers`。yt-dlpエンジンにサイトを登録する |
| `toolsInfo` | 各同梱物の `found`、`version`、`source` |
| `pickFolder` | WindowsのGUIでフォルダを選び、`path` と `canceled` を返す |
| `openFile`、`openFolder` | `path` を受け取り、OSで開く |
| `diagnostics` | `version`、`protocol`、`tools`、`jobs`、`transport`。認証値を含めない |

## 5 ジョブの状態

ジョブは queued から running に進み、必要な場合は postprocessing を経て、done、error、canceled、interrupted のどれかになる。ライブの停止中は stopping になる。前回の未完了の処理は interrupted になる。

percent が100になっただけでは完了とせず、出力を ffprobe で検査してから done にする。

## 6 音声を落とさないための keepAudioStreams

`Variant.keepAudioStreams` は、HLS などで音声が外部のグループになり CODECS が省略されているときに、yt-dlp の不完全な codec の判定によって音声を落とさないための、抽出の契約である。

この契約では、選択したURLを解決し、ffmpeg に video と audio を明示的に map して結合する。

## 7 安全上の扱い

### Cookie と HTTP ヘッダ

`http.cookies` と `http.headers` は、ブラウザの対象サイトから渡す。これらは、処理中のメモリと一時Cookieファイルにだけ保持する。

- Netscape Cookieファイルは、ジョブまたは解析が終わったときに除去する。
- Cookie と HTTP の認証ヘッダは、イベント、履歴、診断に出さない。

### 外部ツールと子プロセス

ツールには、shell を介さずに引数を渡す。子プロセスは Windows の Job Object で所有し、取消や host の終了のときに残さない。

## 8 Go のコアと別のトランスポート

Go のコアは Native Messaging に依存しない。Windows の GUI とツールの起動は、別のアダプターが受け持つ。

開発やローカルでの連携のために、`coapp.exe --stdio` が同じフレームの契約を公開する。ネットワークへ API を公開する処理は含まない。

将来の連携では、`Service.Execute` を別のローカルのトランスポートに接続できる。

## 9 型の原本と試験

- 型の原本：`extension/src/shared/model.ts`、`coapp/internal/model/model.go`
- fixture：`fixtures/protocol.json`
- 日本語のバイト長と、空・巨大・途中で切れた（truncated）フレームの検証：`internal/protocol/protocol_test.go`

---

## 構成の変更

- モード：最小限の移動。原文は見出しの無い段落の並びで、決まった様式に沿っておらず、崩れは段落内の混ざりと、認証情報・コードの場所の散らばりにとどまったため。段落の順番は保った。
- 冒頭に、文書の対象、部品（拡張とcoapp）、読者を書く段落を足した。
- 第1段落 → 1節（伝送、フレーム、host名、拡張ID、標準出力）。「Windows GUI/ツール起動は別アダプター」は8節へ移した。
- 第2・3段落 → 2節。略記の応答、失敗、イベントを、それぞれコードブロックにした。
- 第4段落 → 3節。Cookie と HTTP 認証ヘッダを出さない件は7節へ移し、生の formats の件は3節に残した。
- 表 → 4節。表は列を1つにまとめ、記号の並びを文にした。
- 第6段落 → 型の原本は9節へ、ジョブの状態は5節へ分けた。
- 第7段落 → 6節。第8段落 → 7節（Cookie、子プロセスの2つに分けた）。第9段落 → 8節。第10段落 → 9節。
- 消したもの：なし。未決・将来のまま残したもの：チャンクまたはストリームの追加、`Service.Execute` の別トランスポートへの接続。
