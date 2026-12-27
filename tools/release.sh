#!/usr/bin/env bash
# 一鍵發布：bash tools/release.sh 1.2.0
# 先改好 RELEASE_NOTES.txt。推上去後由 GitHub Actions 建置、核對簽章、發布（需要 4 個 Secrets）。
set -euo pipefail
cd "$(dirname "$0")/.."; V="${1:?用法：bash tools/release.sh 1.2.0}"; [[ "$V" =~ ^[0-9]+\.[0-9]{1,2}\.[0-9]{1,2}$ ]] || { echo "版本號格式要像 1.2.0"; exit 1; }
python3 - "$(tr -d '[:space:]' < VERSION)" "$V" <<'P'
import sys; k = lambda v: [int(x) for x in v.split('.')]
if k(sys.argv[2]) <= k(sys.argv[1]): raise SystemExit('版本號要比目前的 ' + sys.argv[1] + ' 大')
P
echo "$V" > VERSION; python3 web/build.py; git add -A
if git diff --cached --name-only | grep -Ei '\.(jks|keystore|p12)$'; then echo "偵測到金鑰檔，停止"; exit 1; fi
git commit -qm "v$V"; git push -q origin HEAD:main; echo "已推上 v$V，GitHub 正在建置"
