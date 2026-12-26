#!/usr/bin/env bash
# Cai moi truong rieng cho skill vao ~/.talking-head (khong dung toi Python he thong). Chay lai bao nhieu lan cung duoc.
set -e
K="${TH_KHO:-$HOME/.talking-head}"; mkdir -p "$K"
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg
  else echo "Thiếu ffmpeg. Mac: cài Homebrew (https://brew.sh) rồi chạy: brew install ffmpeg. Ubuntu: sudo apt install ffmpeg"; exit 1; fi
fi
PY="${PYTHON:-}"; if [ -z "$PY" ]; then for p in python3.12 python3.13 python3.11 python3.10 python3; do command -v $p >/dev/null && PY=$p && break; done; fi
"$PY" -c 'import sys;sys.exit(sys.version_info<(3,10))' || { echo "Cần Python 3.10 trở lên. Mac: brew install python@3.12"; exit 1; }
[ -x "$K/venv/bin/python" ] || "$PY" -m venv "$K/venv"
P="$K/venv/bin/python"; "$P" -m pip install -q --upgrade pip
"$P" -m pip install -q numpy scipy soundfile opencv-python-headless onnxruntime sherpa-onnx playwright
"$P" -m pip install -q faster-whisper || echo "Không cài được faster-whisper, sẽ dùng bộ bóc lời zipformer (chỉ tiếng Việt)"
if ! { command -v google-chrome || command -v chromium || [ -d "/Applications/Google Chrome.app" ]; } >/dev/null; then "$P" -m playwright install chromium; fi
echo "Xong. Chạy các bước bằng: bash $(cd "$(dirname "$0")" && pwd)/th.sh"
