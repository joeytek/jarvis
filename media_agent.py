import subprocess, time

def sh(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=8).stdout.strip()

def media(action):
    try:
        if action in ("fullscreen", "exit_fullscreen"):
            ids = sh("xdotool", "search", "--onlyvisible", "--class", "vlc|celluloid|xplayer|mpv|totem").split()
            ids = ids or sh("xdotool", "search", "--onlyvisible", "--name", "YouTube|Netflix").split()
            if not ids:
                return "Failed: I found no video window."
            win, want = ids[-1], action == "fullscreen"
            full = lambda: "FULLSCREEN" in sh("xprop", "-id", win, "_NET_WM_STATE")
            sh("xdotool", "windowactivate", "--sync", win)
            if full() != want:
                sh("xdotool", "key", "--clearmodifiers", "f")
                time.sleep(1)
            return "Verified." if full() == want else "Failed: the window did not change."
        if action not in ("play", "pause", "play-pause", "next", "previous", "stop", "status"):
            return "Unknown media action."
        players = sh("playerctl", "-l").split()
        if not players:
            return "Failed: no media player is running."
        states = {n: sh("playerctl", "-p", n, "status") for n in players}
        first = "Paused" if action == "play" else "Playing"
        name = next((n for n in players if states[n] == first), players[0])
        if action != "status":
            sh("playerctl", "-p", name, action)
            time.sleep(.5)
        return f"{name} is now {sh('playerctl', '-p', name, 'status')}."
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"Failed: {type(e).__name__}"
