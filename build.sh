#!/usr/bin/env bash
# 用法: ./build.sh whale-onebot-1.2.45.apk uber-apk-signer.jar
set -euo pipefail
APK="${1:?原版 APK 路径}"
SIGNER="${2:?uber-apk-signer.jar 路径}"
rm -rf work && mkdir work && unzip -q "$APK" -d work
for p in patches/*.py; do echo "== $p"; python3 "$p" work; done
node --check work/assets/container-bot.mjs
node --check work/assets/qq-protocol/transport/server.mjs
cp "$APK" out.apk
( cd work && zip -q -X ../out.apk assets/container-bot.mjs assets/qq-protocol/transport/server.mjs )
java -jar "$SIGNER" --apks out.apk --out .
ls -lh out-aligned-debugSigned.apk
sha256sum out-aligned-debugSigned.apk
