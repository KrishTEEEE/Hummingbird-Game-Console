#!/bin/sh
# Download the pinned NativeLink release for this machine and verify its checksum.
set -e
VERSION=1.10.3
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) TRIPLE=aarch64-apple-darwin ;;
  Linux-x86_64) TRIPLE=x86_64-unknown-linux-musl ;;
  Linux-aarch64) TRIPLE=aarch64-unknown-linux-musl ;;
  *) echo "unsupported platform"; exit 1 ;;
esac
BASE=https://github.com/TraceMachina/nativelink/releases/download/v$VERSION
TMP=$(mktemp -d)
curl -sL -o "$TMP/nl.tar.gz" "$BASE/nativelink-$VERSION-$TRIPLE.tar.gz"
curl -sL -o "$TMP/sums" "$BASE/nativelink-$VERSION.sha256"
(cd "$TMP" && grep "$TRIPLE.tar.gz" sums | sed 's/nativelink-.*tar.gz/nl.tar.gz/' | shasum -a 256 -c -)
mkdir -p "$HOME/.local/nativelink/bin" "$HOME/.local/nativelink/data"
tar xzf "$TMP/nl.tar.gz" -C "$HOME/.local/nativelink/bin" nativelink
echo "installed: $HOME/.local/nativelink/bin/nativelink"
