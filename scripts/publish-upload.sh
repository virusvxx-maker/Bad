#!/usr/bin/env bash
# Publishes an APK dropped into upload/ :  upload/*.apk  (+ optional upload/release.txt)
# release.txt format:  line 1 = version (e.g. 64), next lines = what's new (one per line)
set -euo pipefail
cd "$(dirname "$0")/.."
shopt -s nullglob
apks=(upload/*.apk)
if [ ${#apks[@]} -eq 0 ]; then echo "No APK in upload/ - nothing to do."; exit 0; fi
if [ ${#apks[@]} -gt 1 ]; then echo "Please keep only ONE .apk inside upload/."; exit 1; fi

VERSION=""; NOTES=""
if [ -f upload/release.txt ]; then
  VERSION=$(sed -n '1p' upload/release.txt | tr -d '\r' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
  NOTES=$(sed -n '2,$p' upload/release.txt | tr -d '\r' | sed 's/^[[:space:]]*[-*•][[:space:]]*//;/^[[:space:]]*$/d' | paste -sd';' -)
fi

args=("${apks[0]}")
[ -n "$VERSION" ] && args+=(--version "$VERSION")
[ -n "$NOTES" ] && args+=(--notes "$NOTES")
python3 release.py "${args[@]}"

rm -f upload/*.apk upload/release.txt
echo "Published. upload/ is clean again."
