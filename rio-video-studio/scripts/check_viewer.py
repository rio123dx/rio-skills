"""確認画面の data.js を assets/viewer/schema.json で確かめ、スキーマで見られない食い違いも確かめる。

使い方：uv run --with jsonschema python scripts/check_viewer.py <data.js のパス>
"""

import json, pathlib, re, sys
from jsonschema import Draft202012Validator, FormatChecker

if len(sys.argv) != 2:
    sys.exit("使い方：check_viewer.py <data.js のパス>")
schema_path = pathlib.Path(__file__).resolve().parents[1] / "assets/viewer/schema.json"
data_path = pathlib.Path(sys.argv[1])
src = data_path.read_text(encoding="utf-8")
m = re.search(r"window\.EXPLAINER\s*=\s*(\{.*\})\s*;?\s*$", src, re.S)
if not m:
    sys.exit("data.js に「window.EXPLAINER = {…};」が見つかりません")
try:
    d = json.loads(m.group(1))
except json.JSONDecodeError as e:
    sys.exit(f"「window.EXPLAINER = 」の後ろが厳密な JSON ではありません：{e}")

schema = json.loads(schema_path.read_text(encoding="utf-8"))
problems = [f"{'/'.join(map(str, e.absolute_path)) or '(全体)'}：{e.message}"
            for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(d)]

# スキーマで見られない食い違い
ids = [x["id"] for x in d.get("intent", {}).get("messages", [])]
if len(ids) != len(set(ids)):
    problems.append("intent/messages：id が重複しています")
used = set()
for s in d.get("outline", {}).get("sequences", []):
    for i in s.get("supports", []):
        if i not in ids:
            problems.append(f"outline/sequences/{s['no']}：supports の「{i}」が一番伝えたいことにありません")
        used.add(i)
for i in ids:
    if d.get("outline", {}).get("sequences") and i not in used:
        problems.append(f"intent/messages：「{i}」を支えるシーケンスがありません")
v = d.get("voice", {})
names = [c["name"] for c in v.get("candidates", [])]
for k in ("chosen", "default"):
    if v.get(k) and v[k] not in names:
        problems.append(f"voice/{k}：「{v[k]}」が candidates にありません")
for sc in d.get("script", {}).get("scenes", []):
    if sc.get("reading_check_note") and sc.get("reading_check") != "ng":
        problems.append(f"script/scenes/{sc['no']}：reading_check_note は reading_check が ng のときだけ書きます")

seq_nos = [s["no"] for s in d.get("outline", {}).get("sequences", [])]
scenes = d.get("script", {}).get("scenes", [])
for sc in scenes:
    if "sequence" in sc and seq_nos and sc["sequence"] not in seq_nos:
        problems.append(f"script/scenes/{sc['no']}：sequence の {sc['sequence']} が構成にありません")
if seq_nos and scenes and all("sequence" in sc for sc in scenes):
    for n in seq_nos:
        if n not in {sc["sequence"] for sc in scenes}:
            problems.append(f"outline/sequences/{n}：このシーケンスに当たるシーンがありません")

seen = {}
for sc in d.get("script", {}).get("scenes", []):
    for k in ("sample", "motion"):
        v = sc.get(k)
        if v:
            if v in seen:
                problems.append(f"script/scenes/{sc['no']}/{k}：「{v}」はシーン{seen[v]}でも使われています（見本はそのシーン自身のものだけ）")
            else:
                seen[v] = sc["no"]

fin = d.get("final", {})
ats = [c["at"] for c in fin.get("chapters", [])]
if ats != sorted(ats):
    problems.append("final/chapters：at が時刻の順に並んでいません")
if ats and fin.get("sec") and ats[-1] >= fin["sec"]:
    problems.append("final/chapters：動画の長さより後に始まるチャプターがあります")

# パスの先にファイルがあるか（URL は見ない）
def walk(x, at=""):
    if isinstance(x, dict):
        for k, val in x.items():
            if k in ("file", "sample", "motion", "audio", "video", "stills") and isinstance(val, str) and val and not re.match(r"^[a-z]+://", val):
                if not (data_path.parent / val).exists():
                    problems.append(f"{at}{k}：ファイルがありません（{val}）")
            walk(val, f"{at}{k}/")
    elif isinstance(x, list):
        for n, val in enumerate(x):
            walk(val, f"{at}{n}/")
walk(d)

if problems:
    print("\n".join(problems))
    sys.exit(1)
print("問題なし")
