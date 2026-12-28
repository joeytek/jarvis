# Jarvis for Linux Mint
A desktop assistant with an animated HUD, powered by the Gemini API.
It can read your screen, open sites, type, run commands and save code.

## Setup
    sudo apt install python3-tk python3-pil xdotool
    export GEMINI_API_KEY="your-own-key"
    python3 jarvis.py

## Warning
Read every action before clicking Yes. It can run real commands.
Screenshots and prompts are sent to Google when you use it.

## Optional natural voice (Piper)
    sudo apt install python3-venv alsa-utils espeak-ng
    python3 -m venv ~/jarvis-voice
    ~/jarvis-voice/bin/pip install piper-tts
    ~/jarvis-voice/bin/python -m piper.download_voices en_US-ryan-high --data-dir ~/jarvis-voice
