# Codex でスキルの効き目を確かめる

rio-writing は、会社で使う Codex に「文書をアウトラインから組み立て直す力」を持たせるためのスキルである。Claude はスキルなしでも再構成ができるため、本番の確認は Codex で行う。このフォルダには、Codex でスキルあり・なしを比べるための依頼文とスクリプトがある。

題材は2つで、どちらも AI が書いた本物の文書である。

| 題材 | 原文 | 役割 |
|---|---|---|
| impl | rio-video-helper v0.1.2 の実装メモ | 回帰テスト（Claude での比較で使ったもの） |
| proto | rio-video-helper v0.1.2 の通信仕様 | 文書の種類が違う題材 |

## 1 作業フォルダを作る

リポジトリの外に、Codex が読んでよいものだけを入れた作業フォルダを作る。テスト結果や過去の版が Codex の目に入らないようにするため。

```bash
bash tests/rio-writing/codex/prepare.sh ~/rio-writing-codex-test
```

bash が無い環境では、手で次の形に並べる。

```
rio-writing-codex-test/
  with-skill/
    skill/            rio-writing/SKILL.md と rio-writing/references/ をコピー
    impl/             video-helper-implementation/ の original.md と request.md
    proto/            video-helper-protocol/ の original.md と request.md
    PROMPT-impl.md    prompt-with-skill.md の <CASE> を impl に置き換えたもの
    PROMPT-proto.md   同じく proto に置き換えたもの
  without-skill/
    impl/  proto/     with-skill と同じ original.md と request.md（skill/ は置かない）
    PROMPT-impl.md    prompt-without-skill.md の <CASE> を impl に置き換えたもの
    PROMPT-proto.md   同じく proto に置き換えたもの
```

## 2 Codex で4回動かす

4回とも、新しい Codex のセッションで動かす。前の回の会話が残っていると、比較にならないため。

| 回 | 開くフォルダ | 渡す依頼 |
|---|---|---|
| 1 | `with-skill` | `PROMPT-impl.md` の中身 |
| 2 | `with-skill` | `PROMPT-proto.md` の中身 |
| 3 | `without-skill` | `PROMPT-impl.md` の中身 |
| 4 | `without-skill` | `PROMPT-proto.md` の中身 |

対話で動かすときは、そのフォルダで Codex を起動し、依頼の中身を貼る。コマンドで動かすときの例：

```bash
cd ~/rio-writing-codex-test/with-skill && codex exec "$(cat PROMPT-impl.md)"
```

終わると、各題材のフォルダに `edit.md` ができる。スキルありの回は、作業メモ `worknotes.md` もできる。作業メモを見ると、Codex がスキルのどの手順で何を決めたか（情報の一覧、モードの判定、アウトラインの評価、照合の結果）が分かる。

## 3 読み比べる

どちらがスキル版か分からない形にしてから読む。

```bash
bash tests/rio-writing/codex/blind.sh ~/rio-writing-codex-test
```

`eval/impl` と `eval/proto` に、`A.md` と `B.md` と、保守担当の立場で答える質問 `questions.md` ができる。正解は `eval/key-impl.txt` と `eval/key-proto.txt` にある。

判定はりおが読んで決める。読み比べの観点は次の3つ。

- 初めて読んで、何の文書で、どう分かれているかがすぐ分かるか
- 質問の答えを探すのに、何か所を読む必要があるか
- 原文の情報や確度（未決、未確認、将来の予定）が変わっていないか
- 原文で筋の通っていた並びを、必要もなく崩していないか

別の AI に読者役をさせる場合は、新しいセッションで `eval-prompt.md` を渡す。Claude で行った読者役の評価は、`../video-helper-implementation/v3/eval/` と `../video-helper-protocol/eval-v3*/` にある。

## 4 結果を残す

Codex の結果は、`codex-run-<日付>/` のようなフォルダにして、このフォルダの下に置く。`edit.md`、`worknotes.md`、`eval/`、`key-*.txt`、りおの判定のメモを入れておくと、次にスキルを直すときに追える。
