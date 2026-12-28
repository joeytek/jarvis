#!/bin/sh
cd "$(dirname "$0")"
[ -f "$HOME/.config/jarvis.env" ] && . "$HOME/.config/jarvis.env"
exec "$HOME/jarvis-v6-env/bin/python" jarvis_v62.py "$@"
