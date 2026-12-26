#!/usr/bin/env bash
# Dong goi dist/talking-head-editor.zip de tai len ung dung Claude (Customize > Skills)
set -e
cd "$(dirname "$0")/.."; R="$PWD"; T="$(mktemp -d)"; mkdir -p dist "$T/talking-head-editor"
cp -R SKILL.md LICENSE engine scripts assets references examples "$T/talking-head-editor/"; find "$T" -name '__pycache__' -prune -exec rm -rf {} +
rm -f dist/talking-head-editor.zip; (cd "$T" && zip -qr "$R/dist/talking-head-editor.zip" talking-head-editor); rm -rf "$T"; ls -lh dist/talking-head-editor.zip
