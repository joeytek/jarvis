<p align="center"><img src="jarvis.png" width="128" alt="Cyan reactor"></p>

# J.A.R.V.I.S. 6.5 · Hybrid

A voice assistant for Linux Mint by [Joeytek](https://github.com/joeytek). Use Gemini Live online, or talk to Qwen on your computer when the connection drops. The same PyQt6 dashboard shows which mode is active, microphone activity and system usage.

## Start on Linux Mint

Use Python 3.12 and Cinnamon on X11. From a new terminal, run the following to install in a separate folder. This leaves older desktop shortcuts unchanged.

```bash
sudo apt install git python3-venv libportaudio2 libxcb-cursor0 pulseaudio-utils brightnessctl playerctl xdotool x11-utils libnotify-bin alsa-utils espeak-ng unzip curl
git clone --branch v6.5 https://github.com/joeytek/jarvis.git ~/jarvis-6.5
cd ~/jarvis-6.5
python3 -m venv ~/jarvis-v6-env
source ~/jarvis-v6-env/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
sh run.sh --check
sh run.sh
```

The startup check tests the interface and dependencies. It does not test real audio, a Gemini account or online playback. Without a Gemini key you can immediately type local shortcuts such as `time` and `open calculator`. Install the models below for chat and speech recognition.

## Set up offline voice and chat

Download the models once while connected. Skip the downloads you already have. Model files are separate from this repository.

1. Install [Ollama](https://ollama.com/download/linux), then run `ollama pull qwen2.5:0.5b`. Keep Ollama running locally on port 11434. Simple shortcuts still work if Ollama stops.
2. Install the [Vosk English model](https://alphacephei.com/vosk/models) for microphone input.

```bash
mkdir -p ~/.local/share/jarvis
curl -fL https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip -o ~/.local/share/jarvis/vosk-en.zip &&
unzip -n ~/.local/share/jarvis/vosk-en.zip -d ~/.local/share/jarvis
```

3. Optional — install [Piper](https://github.com/OHF-Voice/piper1-gpl) and the [Alan voice](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_GB/alan/medium). Jarvis uses eSpeak NG if Alan is unavailable.

```bash
python3 -m venv ~/jarvis-piper-env
~/jarvis-piper-env/bin/python -m pip install piper-tts
mkdir -p ~/jarvis-voices
url=https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/alan/medium
curl -fL "$url/en_GB-alan-medium.onnx" -o ~/jarvis-voices/alan.onnx
curl -fL "$url/en_GB-alan-medium.onnx.json" -o ~/jarvis-voices/alan.onnx.json
cd ~/jarvis-6.5
printf 'Hello. Your offline voice is ready.' | sh speak_alan.sh
sh run.sh
```

## Talk hands-free

Select **Stay offline** to try local mode with Wi-Fi on. Enable **Hey Jarvis • offline** once. While **WAKE ON** is visible the microphone listens locally for a wake phrase. The checkbox preference persists across restarts.

| Say or do | What happens |
| --- | --- |
| “Hey Jarvis” or “Hey Computer” | Pause for **LISTENING**, then ask a question. You can also say “Hey Jarvis, what time is it?” |
| “Open calculator” or “set volume to thirty percent” | Runs a supported local shortcut. Type `help` for the full list. |
| Ask a follow-up | The mic pauses during the reply and resumes when **LISTENING** appears. |
| “Stop listening” or about 15 seconds of silence | Returns to wake standby. The mic still monitors for the wake phrase. |
| **End** or “turn off microphone” during a conversation | Disables offline wake detection. |

Wake detection uses speech recognition and can mishear background speech. Only use it where nearby people are comfortable with an active microphone. **Talk** also works for one request at a time with wake detection disabled.

## Connect Gemini Live

For online conversation, web automation and screen analysis, supply your own Gemini API key. In Bash, enter it at the hidden prompt. If you already have a trusted `~/.config/jarvis.env` containing `export GEMINI_API_KEY=...`, run `sh run.sh` directly. Keep this file private. The launcher sources it as shell code.

```bash
cd ~/jarvis-6.5
read -rs -p 'Gemini API key: ' GEMINI_API_KEY
echo
export GEMINI_API_KEY
sh run.sh
```

In automatic mode Jarvis checks reachability of Google's Gemini endpoint about every six seconds. A failed Live session can trigger a 45-second local fallback. A reachability check cannot guarantee API access or quota. Model names can be overridden with JARVIS_LIVE_MODEL and JARVIS_SCREEN_MODEL.

When the connection drops during a voice call, Jarvis can open the local mic for a follow-up. Repeat interrupted requests. When connectivity returns, finish your offline turn or clear your draft. New requests can use Gemini again. The cloud microphone does not automatically reopen. **Stay offline** pauses these connectivity checks and keeps assistant requests local.

## Choose how links open

Website shortcuts can open in any registered default browser. Use a managed browser for page control. These browser tools require online mode.

Run these commands from the extracted project folder. Chrome is the managed default to preserve existing setups. Set one mode per launch, or add an exported JARVIS_BROWSER setting to your private Linux configuration. A value in that file overrides the launch command.

| Linux launch command | What it opens | What to expect |
| --- | --- | --- |
| `JARVIS_BROWSER=default sh run.sh` | Your system default | Links, Google and YouTube searches only. No page control. |
| `JARVIS_BROWSER=chrome sh run.sh` | Installed Google Chrome | Managed profile. Original Linux integration. |
| `JARVIS_BROWSER=edge sh run.sh` | Installed Microsoft Edge | Managed profile via the msedge channel. |
| `JARVIS_BROWSER=chromium sh run.sh` | Playwright Chromium | Install its engine first. |
| `JARVIS_BROWSER=firefox sh run.sh` | Playwright Firefox | Uses the Playwright build. Your regular Firefox profile stays separate. |
| `JARVIS_BROWSER=webkit sh run.sh` | Playwright WebKit | A separate engine, without Safari integration. |
| `JARVIS_BROWSER=brave sh run.sh` | Installed Brave | Experimental. Set JARVIS_BRAVE_PATH to the executable if needed. |

App shortcuts such as Gmail use the system browser. For follow-up commands, start with a managed search. Try “Search YouTube for MKBHD”, wait for the results, then say “Play the first result” and “Full screen video”. Type `exit fullscreen` to return. Fullscreen requires an accessible video in the managed tab. Site changes, consent dialogs, embedded players and protected playback may limit automation. The separate desktop media tool can still control compatible players.

The table describes configuration options. This version still needs live validation on each browser. See [Playwright browser builds and channels](https://playwright.dev/python/docs/browsers).

For the bundled engines, install only the one you want. For example, run `python -m playwright install firefox` in the activated environment. Replace firefox with chromium or webkit for those modes. Installed Chrome and Edge use their own executables.

## More online features

- **Memory** — Say “Remember that I like Python.” Reconnect and ask “What do you remember?” List notes before asking to forget a specific number. Jarvis stores requested notes, not an archive of conversations.
- **Timers** — Say “Set a one-minute timer for tea.” Linux desktop notifications require a running session. Timers do not survive a reboot.
- **Desktop controls** — Type `volume 30` or `brightness 40`. Brightness targets intel_backlight and has a 10% minimum. Playback uses playerctl with compatible players. Desktop fullscreen uses X11 window detection and a shortcut. Check the selected window when multiple players are open.
- **Folders and commands** — Ask to list Downloads. Review any proposed shell command before approving it. Approval allows execution with your user permissions.
- **Screen questions** — Review the screenshot before sending it. Reading a managed page can send its text without a screenshot.
- **Online wake word** — Optional on Linux. Requires arecord and a separate ~/jarvis-voice environment with openwakeword, its ONNX dependencies and Hey Jarvis model files. Start mic works independently.

## Windows preview

The Windows launcher uses the earlier online interface. Hybrid mode and offline hands-free support are Linux-only. Untested on Windows. In PowerShell with Python 3.12 installed, run from the extracted folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
$env:JARVIS_BROWSER = "edge"
.\run.cmd --check
.\run.cmd
```

Set GEMINI_API_KEY privately in your environment for Live. The Windows preview targets the HUD, mic, chat, browser, notes, folder viewing and a limited app list. Linux shell tools, wake word, desktop media, brightness, volume and notification timers are disabled or unavailable.

## Privacy and release checks

Offline notes live in a separate plaintext file at `~/.local/share/jarvis/offline.db`. Use `remember ...` and `notes` in local mode. They are not automatically included in Gemini sessions. Local questions go to Ollama and recent chat context stays in memory.

Online notes are plaintext in `~/.local/share/jarvis/memory.db`. The latest 40 are included in each Gemini Live session. Avoid saving sensitive information. Forgetting a note does not retract data already sent. Active mic audio, messages, page text, approved screenshots, filenames and command results can reach Google. The command filter is not a sandbox. Browser actions may affect signed-in accounts. Managed profiles under `~/.local/share/jarvis-*` persist between sessions. Chrome reuses the V6.3 managed profile. Keep profiles, databases, logs, keys and recordings out of Git.

Run `python -m unittest -v` for offline tests. Run `JARVIS_BROWSER=chrome python check_browser.py` in the activated environment for a local page and tab test in a temporary profile. Repeat with each managed option. Test real playback, fullscreen, voice, timers and the taskbar separately. The executable retains its historical jarvis_v62.py filename and jarvis62 desktop ID for launcher compatibility. This version does not change existing shortcuts.
