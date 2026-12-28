#!/bin/sh
cd "$(dirname "$0")" || exit 1
if [ -f "$HOME/.config/jarvis.env" ]; then
    set -a
    . "$HOME/.config/jarvis.env"
    set +a
fi
exec "$HOME/jarvis-v6-env/bin/python" jarvis_hybrid.py "$@"
