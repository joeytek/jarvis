#!/bin/sh
V="$HOME/jarvis-voice"
f=$(mktemp --suffix=.wav)
if "$V/bin/python" -m piper -m en_US-ryan-high --data-dir "$V" -f "$f" -- "$1"; then
  aplay -q "$f"
else
  espeak-ng -v en-gb -- "$1"
fi
rm -f "$f"
