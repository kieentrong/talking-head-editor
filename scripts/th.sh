#!/usr/bin/env bash
# th.sh <lenh> <tham so...>   chay mot buoc bang moi truong Python rieng cua skill
H="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; K="${TH_KHO:-$HOME/.talking-head}"; PY="$K/venv/bin/python"; [ -x "$PY" ] || PY=python3
L="chuan_bi boc_loi cat lap kiem_tra tach_nguoi xuat bang_kiem ra_premiere"
case " $L " in *" $1 "*) c="$1"; shift; exec "$PY" "$H/$c.py" "$@";; *) echo "Các lệnh: $L"; exit 1;; esac
