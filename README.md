# J.A.R.V.I.S. 6.2

A voice-controlled desktop assistant for Linux Mint with an animated holographic HUD.
Built by [joeytek](https://github.com/joeytek). Still in development.

## Features
- Live voice and typed conversations (Gemini Live)
- "Hey Jarvis" wake word
- Animated reactor and system monitor
- Browser control: search, pick results, play and pause videos
- Help with practice questions from a web page
- Open folders and list their contents
- Run commands, only after you approve each one

## Requirements
Linux Mint (X11), Python 3.12, Google Chrome and a Gemini API key.

## Install
    git clone https://github.com/joeytek/jarvis.git ~/jarvis
    python3 -m venv ~/jarvis-v6-env
    ~/jarvis-v6-env/bin/pip install -r ~/jarvis/requirements.txt

Save your key in `~/.config/jarvis.env`:

    export GEMINI_API_KEY='your-key'

## Run
    sh ~/jarvis/run.sh

The wake word also needs `openwakeword` installed in `~/jarvis-voice`.

## Privacy and safety
Microphone audio, messages, page text, file names and command results can be sent to Google.
Read every command before clicking Yes.
