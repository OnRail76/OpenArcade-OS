#!/usr/bin/env bash
set -Eeuo pipefail
D="$(cd -- "$(dirname "$0")/.." && pwd -P)"
URL=https://cdimage.ubuntu.com/xubuntu/releases/26.04/release
NAME=xubuntu-26.04.1-desktop-amd64.iso
mkdir -p "$D/cache/iso"
cd "$D/cache/iso"
# SHA256SUMS procede del directorio oficial y debe coincidir con ISO exacta.
curl --fail --location --retry 4 --connect-timeout 30 -o SHA256SUMS.new "$URL/SHA256SUMS"
[[ -s SHA256SUMS.new ]] || { echo 'Sin SHA256SUMS oficial'; exit 1; }
mv SHA256SUMS.new SHA256SUMS
awk -v n="$NAME" '$2=="*"n || $2==n {print $1 "  " n; good=1} END{if(!good)exit 3}' SHA256SUMS > ISO.sha256
[[ -s ISO.sha256 ]] || { echo 'No consta la ISO requerida en SHA256SUMS';exit 1; }
if [[ ! -s $NAME ]];then
 curl --fail --location --retry 4 --connect-timeout 30 --continue-at - -o "$NAME" "$URL/$NAME"
fi
sha256sum -c ISO.sha256
echo "[TCW] ISO Xubuntu oficial verificada: $(pwd)/$NAME"
