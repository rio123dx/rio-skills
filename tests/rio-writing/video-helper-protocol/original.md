# 通信契約 v1

トランスポートはChrome Native Messagingの標準入出力。4-byte little-endian **UTF-8 byte長**＋JSON。host名 `com.rio.vdh_clone`、固定拡張ID `pgmnaehofaeipikjoeeoammkfggdcflg`。stdoutにログを混ぜない。Windows GUI/ツール起動は別アダプター。

```json
{ "v": 1, "kind": "req", "id": "unique-id", "method": "ping", "params": {} }
```

レスポンス：`{v:1,kind:"res",id,ok:true,result}`。失敗：`{v:1,kind:"res",id,ok:false,error:{code:"E_OPERATION",message,retryable:true}}`。イベント：`{v:1,kind:"evt",event:"job",data:Job}`。各要求は独立して返信され、ジョブイベントは要求間に届く。要求IDは呼出側でUUIDを発行。

hostの入力上限8MiB、出力は1,000,000byte以下。現在はチャンク通信を実装せず、probe結果を画質・言語・字幕等へ縮約し、ジョブ台帳を500件に制限。大量の生formats、CookieやHTTP認証ヘッダをイベント・履歴・診断へ出さない。将来の大きな連携データには別の版でチャンク/ストリームを追加する。

| method              | params/result                                           |
| ------------------- | ------------------------------------------------------- |
| hello               | protocol/coappVersion/tools/capabilities/config         |
| ping                | UTC epoch millisecond                                   |
| probe               | url/http/languages → Media。90秒、接続終了で取消        |
| download            | DownloadParams → queued Job。以降jobイベント            |
| convert             | jobId,inputPath,to,output → queued Job                  |
| cancel              | jobId,mode:"abort"/"stop"。ライブstopは出力確定         |
| listJobs            | jobs。前回の未完了処理はinterrupted                     |
| setConfig           | saveDir（絶対パス）,maxConcurrent（1～16、既定6）       |
| setPlugins          | schemaVersion:1,providers。yt-dlpエンジンのサイト登録   |
| toolsInfo           | 各同梱物のfound/version/source                          |
| pickFolder          | Windows GUI → path,canceled                             |
| openFile/openFolder | path → OSで開く                                         |
| diagnostics         | version/protocol/tools/jobs/transport。認証値を含めない |

型の原本は `extension/src/shared/model.ts` と `coapp/internal/model/model.go`。ジョブ状態は queued → running → postprocessing（必要な場合）→ done/error/canceled/interrupted。ライブ停止中はstopping。percent=100だけでは完了扱いにせず、出力をffprobe検査してからdoneとする。

`Variant.keepAudioStreams` は、音声が外部グループになりCODECSを省略したHLS等で、yt-dlpの不完全なcodec判定によって音声を落とさないための抽出契約。選択したURLを解決し、ffmpegへ明示的にvideo/audioをmapして結合する。

http.cookies/headersはブラウザの対象サイトから渡し、処理中のメモリと一時Cookieファイルだけに保持する。Netscape Cookieファイルはジョブ/解析終了時に除去する。ツール引数はshellを介さず渡す。Windows Job Objectで子プロセスを所有し、取消・host終了時に残留させない。

GoコアはNative Messagingに依存しない。将来の連携では `Service.Execute` を別のローカルトランスポートに接続できる。開発/ローカル連携用に `coapp.exe --stdio` が同じフレーム契約を公開する。ネットワークへAPIを公開する処理は含まない。

fixtureは `fixtures/protocol.json`、日本語byte長・空/巨大/truncatedフレームの検証は `internal/protocol/protocol_test.go`。
