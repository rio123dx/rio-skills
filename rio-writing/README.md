# rio-writing

日本語の文書を、原文の情報と意図を保ったまま、読者が理解しやすく探しやすい文書に直すスキル。決まった目次がある文書は目次を保って中身を直し、目次が崩れた文書はアウトラインから組み直す。会社で使う Codex に、この組み立て直しをさせることを狙っている。

## 手順

1. 情報を洗い出す
2. 文書を把握する（種類、読者、伝えること）
3. モードを決める（直す、または組み直す）
4. アウトラインを決める（組み直すときも、崩れている分だけ動かす）
5. 書く（両モードで共通の決まり）
6. 原文と照合する
7. 読者の立場で評価する（りおのルールは、ここで観点として使う）

## 構成

```
SKILL.md                  スキル本体（手順、作業メモの形、文の直し方、渡すもの）
references/example.md     架空のメモで組み直すモードを通した例と、直すモードの短い例
references/rubric.md      文や語の細かい評価の観点
```

説明資料は [docs/rio-writing](../docs/rio-writing/README.md)、テストは [tests/rio-writing](../tests/rio-writing/README.md) にある。版ごとの設計判断は [design-decisions.md](../docs/rio-writing/design-decisions.md)。

## 使い方

依頼例：「rio-writing でこの設計書を直して」「rio-writing で、目次は変えずにこの報告を直して」「rio-writing で評価だけして（書き換えない）」「rio-writing でこのメモから手順書を書いて」。
