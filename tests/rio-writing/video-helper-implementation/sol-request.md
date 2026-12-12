# Sol に頼む依頼文（次のテスト用）

Claude は素でも読みやすく書くので、ルール1・3・4・5 の効き目は Claude の推敲では見えにくい。そこで、Codex病が出やすい別のAIで、題材づくりと推敲の両方をやってもらう。

## 1 題材をつくる（Sol に渡す）

rio-video-helper の main を開いた状態で、次をそのまま渡す。

```
このリポジトリの extension/ と coapp/ のコードを読んで、Rio Video Helper の設計書を日本語の Markdown で書いてください。
- 読者は、このツールの保守や機能追加をこれから担当する開発者です。
- docs/、README.md、AGENTS.md は読まないでください。コードから分かることだけで書いてください。
- 長さの目安は 3,000〜5,000字です。見出しの構成はお任せします。
```

できた設計書を `sol-original.md` としてこのフォルダに置く。

## 2 推敲する（同じ Sol で、新しい会話を2つ）

- スキルなし：`sol-original.md` と [request.md](request.md) だけを渡す。
- スキルあり：上の2つに、`rio-writing/SKILL.md` と `rio-writing/references/rubric.md` を足し、「SKILL.md に従い、skill-diagnosis.md・skill-edit.md・skill-changes.md の3つを書いて」と頼む。

結果を `sol-plain-edit.md`、`sol-skill-diagnosis.md`、`sol-skill-edit.md`、`sol-skill-changes.md` として置けば、この README と同じ形で比べる。
