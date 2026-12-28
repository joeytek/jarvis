<p align="center"><img src="jarvis.png" width="128" alt="Cyan reactor"></p>

# J.A.R.V.I.S. 6.4

A desktop voice assistant by [Joeytek](https://github.com/joeytek). The PyQt6 HUD combines Gemini Live conversations, a voice-reactive reactor and system monitoring. Linux Mint with Cinnamon on X11 is the primary target.

**You can open links and searches in any browser registered as your system default.** For hands-free control of a page, choose a managed browser. Jarvis opens a separate profile and cannot see your ordinary tabs through that connection.

## Does Jarvis work offline?

**Partly.** Once installed, Jarvis can show the HUD and handle a few exact typed shortcuts without an internet connection or Gemini API key. Voice commands and general chat require Gemini Live.

| Feature | What works offline on Linux Mint |
| --- | --- |
| HUD and system monitor | View CPU, memory, disk and battery readings where available. |
| Volume | Type `volume 30` or `set volume to 25%` in the chat box. Requires `pactl`. Range is 0–100%. |
| Brightness | Type `brightness 40`. Requires `brightnessctl` and access to `intel_backlight`. Range is 10–100%. |
| Video fullscreen | Type `fullscreen` or `exit fullscreen` for an already loaded video in a managed browser. Streaming may stop when the buffer runs out. |
| Wake word | With the optional model installed, “Hey Jarvis” is detected locally. Responding to the next sentence needs internet. |
| Screen preview | You can capture and review a screenshot locally. Sending it for analysis needs internet. |

**What still needs a connection?** Spoken instructions, general typed requests, web searches and AI explanations need internet. Jarvis also uses Gemini to interpret requests to launch apps, manage notes, set timers, control desktop players, list folders or run commands. Notes remain on disk while offline, and a timer already started can still notify you while your desktop session is running.

**Try it offline:** Turn off **Spoken greeting on start**, end any Live session and disconnect Wi-Fi or Ethernet. Type `volume 30` in the Jarvis chat box. This changes your actual volume, so note the previous level first. Saying the same words aloud requires a connection.

## Choose how links open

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

## Linux Mint setup

Use Python 3.12. From the project folder on a fresh setup, run the following. Existing V6 users can reuse their environment after checking dependencies.

```bash
sudo apt install python3-venv libportaudio2 libxcb-cursor0 pulseaudio-utils brightnessctl playerctl xdotool x11-utils libnotify-bin alsa-utils
python3 -m venv ~/jarvis-v6-env
source ~/jarvis-v6-env/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
sh run.sh --check
```

For the bundled engines, install only the one you want. For example, run `python -m playwright install firefox` in the activated environment. Replace firefox with chromium or webkit for those modes. Installed Chrome and Edge use their own executables.

For a first session, enter your Gemini key at a hidden prompt in Bash.

```bash
read -rs -p 'Gemini API key: ' GEMINI_API_KEY
echo
export GEMINI_API_KEY
sh run.sh
```

The launcher also sources your own trusted `~/.config/jarvis.env` if present. Keep it private. Use `export GEMINI_API_KEY=...` in that file. The app retains the supplied Gemini model defaults. Override JARVIS_LIVE_MODEL and JARVIS_SCREEN_MODEL if your account requires different models. Model access, billing and microphone permissions depend on your setup.

## Try the features

- **Memory** — Say “Remember that I like Python.” Reconnect and ask “What do you remember?” List notes before asking to forget a specific number. Jarvis stores requested notes, not an archive of conversations.
- **Timers** — Say “Set a one-minute timer for tea.” Linux desktop notifications require a running session. Timers do not survive a reboot.
- **Desktop controls** — Type `volume 30` or `brightness 40`. Brightness targets intel_backlight and has a 10% minimum. Playback uses playerctl with compatible players. Desktop fullscreen uses X11 window detection and a shortcut. Check the selected window when multiple players are open.
- **Folders and commands** — Ask to list Downloads. Review any proposed shell command before approving it. Approval allows execution with your user permissions.
- **Screen questions** — Review the screenshot before sending it. Reading a managed page can send its text without a screenshot.
- **Wake word** — Optional on Linux. Requires arecord and a separate ~/jarvis-voice environment with openwakeword, its ONNX dependencies and Hey Jarvis model files. Start mic works independently.

## Windows preview

Untested on Windows. In PowerShell with Python 3.12 installed, run from the extracted folder.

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

Saved notes are plaintext in `~/.local/share/jarvis/memory.db`. The latest 40 are included in each Gemini Live session. Avoid saving sensitive information. Forgetting a note does not retract data already sent. Active mic audio, messages, page text, approved screenshots, filenames and command results can reach Google. The command filter is not a sandbox. Browser actions may affect signed-in accounts. Managed profiles under `~/.local/share/jarvis-*` persist between sessions. Chrome reuses the V6.3 managed profile. Keep profiles, databases, logs, keys and recordings out of Git.

Run `python -m unittest -v` for offline tests. Run `JARVIS_BROWSER=chrome python check_browser.py` in the activated environment for a local page and tab test in a temporary profile. Repeat with each managed option. Test real playback, fullscreen, voice, timers and the taskbar separately. The executable retains its historical jarvis_v62.py filename and jarvis62 desktop ID for launcher compatibility. This version does not change existing shortcuts.
