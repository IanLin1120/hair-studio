#!/usr/bin/env bash
# 一鍵發布：bash tools/release.sh 1.0.1
# 先改好 RELEASE_NOTES.txt。儲存庫有設定 4 個 Secrets 時，推上去後由 GitHub Actions 建置；
# 本機有 KEYSTORE_FILE 等環境變數時，直接在本機建置、簽章、上傳。
set -euo pipefail
cd "$(dirname "$0")/.."; V="${1:?用法：bash tools/release.sh 1.0.1}"; [[ "$V" =~ ^[0-9]+\.[0-9]{1,2}\.[0-9]{1,2}$ ]] || { echo "版本號格式要像 1.0.1"; exit 1; }
OLD=$(tr -d '[:space:]' < VERSION); python3 - "$OLD" "$V" "$([ -f version.json ] && echo 1 || echo 0)" <<'P'
import sys; k = lambda v: [int(x) for x in v.split('.')]
if k(sys.argv[2]) < k(sys.argv[1]) or (sys.argv[3] == '1' and k(sys.argv[2]) == k(sys.argv[1])): raise SystemExit('版本號要比目前的 ' + sys.argv[1] + ' 大')
P
echo "$V" > VERSION
if [ -n "${KEYSTORE_FILE:-}" ]; then bash tools/build_apk.sh; python3 tools/publish.py build/signed.apk; MSG="release: v$V [skip ci]"; else MSG="v$V"; fi
git add -A; if git diff --cached --name-only | grep -Ei '\.(jks|keystore|p12)$'; then echo "偵測到金鑰檔，停止"; exit 1; fi
git commit -qm "$MSG"; if git remote get-url origin >/dev/null 2>&1; then git push -q origin HEAD:main; fi; echo "完成 v$V"
