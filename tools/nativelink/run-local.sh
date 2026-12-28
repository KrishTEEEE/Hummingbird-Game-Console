#!/bin/sh
# Start a local NativeLink cache server (AC + CAS on disk) in the foreground.
# Binary: NativeLink release, installed by tools/nativelink/install.sh into ~/.local/nativelink/bin.
exec "$HOME/.local/nativelink/bin/nativelink" "$(dirname "$0")/local-cache.json5"
