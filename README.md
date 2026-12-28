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

## Optional "Hey Jarvis" wake word
    ~/jarvis-voice/bin/pip install --no-deps openwakeword==0.6.0
    ~/jarvis-voice/bin/pip install onnxruntime numpy scipy scikit-learn requests tqdm
    ~/jarvis-voice/bin/python -c "from openwakeword.utils import download_models; download_models(['hey_jarvis'])"

---

# 🚀 JARVIS V4.1

A futuristic AI-powered desktop assistant for Linux Mint, featuring a voice-reactive 3D holographic interface.

## ✨ Features

- 3D holographic reactor
- Real-time microphone-reactive animations
- Hey Jarvis wake-word detection
- Continuous hands-free conversations
- Gemini AI integration
- Screen recognition and analysis
- Natural voice synthesis
- Smart application launching
- Live CPU, RAM, disk and battery monitoring
- Transparent desktop interface
- Floating mini assistant
- Fullscreen mode

## ⌨️ Keyboard Shortcuts

| Shortcut | Function |
|----------|----------|
| F11 | Fullscreen |
| Esc | Exit fullscreen or cancel recording |
| Ctrl + G | Glass mode |
| Ctrl + M | Mini mode |
| Ctrl + P | Always on top |
| Ctrl + H | Chat history |
| Ctrl + B | Borderless mode |

## ▶️ Launch V4.1

After completing the required API and voice configuration:

```bash
cd ~/jarvis
source ~/.config/jarvis.env
python3 jarvis_v3.py
```

## 🔒 Privacy

- Wake-word detection runs locally.
- Voice commands and optional screenshots are processed by Gemini.
- Trusted applications can launch automatically.
- Other supported desktop actions require confirmation.
- API keys must remain outside the repository.

## 🛠️ Technologies

- Python
- Tkinter
- Google Gemini
- Piper TTS
- OpenWakeWord
- Linux Mint
- X11

## 👨‍💻 Developer

**Joey Asiedu**

GitHub: https://github.com/joeytek

Version: 4.1

