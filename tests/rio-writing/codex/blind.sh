#!/usr/bin/env bash
# Codex の結果を、どちらがスキル版か分からない A/B にする。
# 使い方: bash tests/rio-writing/codex/blind.sh [作業フォルダ]
set -euo pipefail
repo="$(cd "$(dirname "$0")/../../.." && pwd)"
out="${1:-$HOME/rio-writing-codex-test}"
for case in impl proto; do
  d="$out/eval/$case"; mkdir -p "$d"
  cp "$out/with-skill/$case/original.md" "$d/original.md"
  if [ "$case" = impl ]; then q=video-helper-implementation/v3/eval; else q=video-helper-protocol/eval-v3; fi
  cp "$repo/tests/rio-writing/$q/questions.md" "$d/questions.md"
  skill="$(python3 -c "import sys;s=open(sys.argv[1],encoding='utf-8').read();i=s.find('\n## 構成の変更');print(s if i<0 else s[:i].rstrip()+'\n',end='')" "$out/with-skill/$case/edit.md")"
  if [ $((RANDOM % 2)) -eq 0 ]; then a=skill; else a=plain; fi
  if [ $a = skill ]; then
    printf '%s' "$skill" > "$d/A.md"; cp "$out/without-skill/$case/edit.md" "$d/B.md"; echo "A=スキルあり, B=スキルなし" > "$out/eval/key-$case.txt"
  else
    cp "$out/without-skill/$case/edit.md" "$d/A.md"; printf '%s' "$skill" > "$d/B.md"; echo "A=スキルなし, B=スキルあり" > "$out/eval/key-$case.txt"
  fi
done
echo "eval/impl と eval/proto に A.md と B.md を作りました。正解は eval/key-*.txt にあります（読む前に開かないでください）。"
