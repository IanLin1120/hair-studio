#!/usr/bin/env bash
# 不用 Gradle 的本機建置。需要 aapt、dalvik-exchange、zipalign、apksigner、ANDROID_JAR（android-34 的 android.jar）
# 簽章：KEYSTORE_FILE、KEYSTORE_PASSWORD、KEY_ALIAS、KEY_PASSWORD
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$ROOT/build"; VER="$(tr -d '[:space:]' < "$ROOT/VERSION")"; IFS=. read -r A B C <<< "$VER"; CODE=$((A*10000+B*100+C)); PKG=com.ian.hairstudio
export JAVA_TOOL_OPTIONS=; rm -rf "$OUT"; mkdir -p "$OUT/cls" "$OUT/gen"; python3 "$ROOT/tools/manifest.py"; python3 "$ROOT/web/build.py"
sed -e "s#res/android\" *>#res/android\" package=\"$PKG\">#" -e "s#\${applicationId}#$PKG#g" "$ROOT/app/src/main/AndroidManifest.xml" > "$OUT/AndroidManifest.xml"
aapt package -f -m -J "$OUT/gen" -M "$OUT/AndroidManifest.xml" -S "$ROOT/app/src/main/res" -A "$ROOT/app/src/main/assets" -I "$ANDROID_JAR" -F "$OUT/unsigned.apk" --min-sdk-version 26 --target-sdk-version 35 --version-code "$CODE" --version-name "$VER"
javac -nowarn -source 8 -target 8 -encoding UTF-8 -bootclasspath "$ANDROID_JAR" -d "$OUT/cls" $(find "$ROOT/app/src/main/java" "$OUT/gen" -name '*.java') 2>&1 | grep -v -E 'warning|^Note' || true
test -f "$OUT/cls/com/ian/hairstudio/MainActivity.class"
dalvik-exchange --dex --min-sdk-version=26 --output="$OUT/classes.dex" "$OUT/cls"
(cd "$OUT" && aapt add unsigned.apk classes.dex >/dev/null); zipalign -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
apksigner sign --ks "$KEYSTORE_FILE" --ks-pass env:KEYSTORE_PASSWORD --ks-key-alias "$KEY_ALIAS" --key-pass env:KEY_PASSWORD --min-sdk-version 26 --v4-signing-enabled false --out "$OUT/signed.apk" "$OUT/aligned.apk"
apksigner verify --verbose --print-certs "$OUT/signed.apk" | grep -E 'v2 scheme|v3 scheme|SHA-256 digest|ERROR' | head -4
