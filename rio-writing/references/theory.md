# 理論の裏付けと学習資料

りおの観察視点を出発点として、関連する学問を参照する。ここでの対応は実装のための仮説であり、各学説がそのまま本スキルの規則を保証するわけではない。

| 理論・概念 | 本スキルでの利用 | 注意点 |
|---|---|---|
| 古典修辞学 Inventio（発想） | 主題、論拠、材料の選択 | 主題の発見だけを意味しない |
| Dispositio（配置） | 論旨と情報開示の順序 | すべて結論先出しにする必要はない |
| Elocutio（措辞） | 表現、文体、語彙の選択 | 禁止語の一覧とは異なる |
| Memoria（記憶） | 発表者が内容を記憶する古典的な部門 | LLMのメモリと同一視しない |
| Actio/Pronuntiatio（発表） | 音声・発表媒体での届け方 | 文章のみでは適用範囲が限られる |
| Decorum（適切性） | 読者・状況・目的に適した文体 | 五部門とは別の観点 |
| Ethos/Logos/Pathos | 信頼性、論証、感情への働きかけ | 信頼や感情を操作するための規則ではない |
| 修辞構造理論（RST） | 段落・文の機能的な関係、階層構造 | supports は本スキル独自の簡易関係。RSTの厳密な注釈体系ではない |
| 語用論・会話の含意 | 文脈に応じて推論される意味 | 含意と単なる連想を区別する |
| 統語論・日本語文法 | 主述、修飾、助詞、活用、並列 | 学校文法と他の文法理論の分類差に注意 |
| スキーマ・認知負荷 | 前提知識、情報提示順序の設計 | 読者の知識や負荷は実測なしに断定しない |
| 文体計量学 | 文長、語彙、形式等の観測 | 人間らしさと伝達品質は別の評価対象 |

## 参照資料

- [Silva Rhetoricae, The Canons of Rhetoric](https://rhetoric.byu.edu/Canons/Canons.htm) — 古典修辞学の用語と五部門の学習。
- [Rhetorical Structure Theory](https://www.sfu.ca/rst/) — テキストの機能的な関係と階層構造。Mann & Thompson (1988), Rhetorical Structure Theory: Toward a functional theory of text organization, Text 8(3), 243–281.
- [Stanford Encyclopedia of Philosophy: Pragmatics](https://plato.stanford.edu/entries/pragmatics/) — 発話、文脈、推論。
- [Stanford Encyclopedia of Philosophy: Implicature](https://plato.stanford.edu/entries/implicature/) — 含意に関する学説。
- [文化庁 国語施策](https://www.bunka.go.jp/seisaku/kokugo_nihongo/kokugo_shisaku/index.html) — 「公用文作成の考え方」「敬語の指針」。公用文の規範をあらゆる文章へ強制しない。
- Sweller (1988), Cognitive load during problem solving: Effects on learning, Cognitive Science 12(2), 257–285. [DOI](https://doi.org/10.1207/s15516709cog1202_4) — 認知負荷に関する基礎研究。一般文書への適用は要検証。
- [Agent Skills specification](https://agentskills.io/specification) — スキルの形式。

## 項目ごとの検証記録

リポジトリ内の[一次資料と22項目の対応](../../research/rio-writing/evidence.md)では、資料が直接扱う範囲と、文章作成への応用を区別した。[既存OSSとの比較](../../research/rio-writing/comparison.md)には読んだ版、実装上の重なり、採用した観察方法を記録した。上の入門資料には二次資料も含む。スキル単体で使う際は、本文と評価規範だけで執筆・レビューできる。
