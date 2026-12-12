#!/usr/bin/env bash
# Codex でスキルあり・なしを比べるための作業フォルダを、リポジトリの外に作る。
# 使い方: bash tests/rio-writing/codex/prepare.sh [作業フォルダ]   （既定: ~/rio-writing-codex-test）
set -euo pipefail
repo="$(cd "$(dirname "$0")/../../.." && pwd)"
out="${1:-$HOME/rio-writing-codex-test}"
if [ -e "$out" ]; then echo "すでにあります: $out" >&2; exit 1; fi
for side in with-skill without-skill; do
  for case in impl proto; do mkdir -p "$out/$side/$case"; done
  cp "$repo/tests/rio-writing/video-helper-implementation/original.md" "$repo/tests/rio-writing/video-helper-implementation/request.md" "$out/$side/impl/"
  cp "$repo/tests/rio-writing/video-helper-protocol/original.md" "$repo/tests/rio-writing/video-helper-protocol/request.md" "$out/$side/proto/"
done
mkdir -p "$out/with-skill/skill"
cp -r "$repo/rio-writing/SKILL.md" "$repo/rio-writing/references" "$out/with-skill/skill/"
for case in impl proto; do
  sed "s/<CASE>/$case/g" "$repo/tests/rio-writing/codex/prompt-with-skill.md" > "$out/with-skill/PROMPT-$case.md"
  sed "s/<CASE>/$case/g" "$repo/tests/rio-writing/codex/prompt-without-skill.md" > "$out/without-skill/PROMPT-$case.md"
done
echo "作りました: $out"
find "$out" -type f | sort
