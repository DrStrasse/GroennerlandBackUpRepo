#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
W="$ROOT/.local/wine"
export PATH="$W/usr/lib/wine:$PATH"
export LD_LIBRARY_PATH="$W/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export WINEPREFIX="${WINEPREFIX:-$ROOT/.cache/wine-groennerland}"
export WINEARCH=win64
exec "$W/usr/bin/proot" -b "$W/usr/share/wine:/usr/share/wine" -b "$W/usr/lib/wine:/usr/lib/wine" -b "$W/usr/lib/x86_64-linux-gnu/wine:/usr/lib/x86_64-linux-gnu/wine" "$W/usr/lib/wine/wine64" "$@"
