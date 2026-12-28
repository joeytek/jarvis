#!/bin/sh
# Accept a single local reply on stdin. Keep generated audio private.
set -u
umask 077
text=$(cat)
python="$HOME/jarvis-piper-env/bin/python"
model="$HOME/jarvis-voices/alan.onnx"
if [ -x "$python" ] && [ -s "$model" ] && [ -s "$model.json" ]; then
    wav=$(mktemp --suffix=.wav) || exit 1
    trap 'rm -f "$wav"' EXIT
    module=piper
    if "$python" -c 'import importlib.util,sys; sys.exit(importlib.util.find_spec("piper_tts") is None)'; then
        module=piper_tts
    fi
    if "$python" -m "$module" -m "$model" -f "$wav" -- "$text" && aplay -q "$wav"; then
        exit 0
    fi
fi
printf '%s' "$text" | espeak-ng -v en-gb --stdin
