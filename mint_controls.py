import re
import subprocess

def run(*args):
    return subprocess.check_output(
        args, text=True,
        stderr=subprocess.STDOUT,
        timeout=5
    ).strip()

def control(action, value=None):
    light = ("brightnessctl", "-d", "intel_backlight")
    sink = "@DEFAULT_SINK@"

    try:
        if action in ("volume", "brightness"):
            if type(value) is float and value.is_integer():
                value = int(value)

            if type(value) is not int or not 0 <= value <= 100:
                return "Please specify an integer from 0 to 100."

            if action == "volume":
                run("pactl", "set-sink-volume", sink, f"{value}%")
                output = run("pactl", "get-sink-volume", sink)
                levels = re.findall(r"\d+%", output)

                if not levels:
                    return "Volume change requested. Readback unavailable."

                return "Volume " + levels[0] + ". " + run(
                    "pactl", "get-sink-mute", sink
                )

            if value < 10:
                return "Minimum brightness is 10 percent."

            run(*light, "set", f"{value}%")
            now = int(run(*light, "get"))
            top = int(run(*light, "max"))

            return f"Brightness {100*now/top:.0f}%."

        if action in ("mute", "unmute"):
            run("pactl", "set-sink-mute", sink,
                "1" if action == "mute" else "0")
            return run("pactl", "get-sink-mute", sink)

        if action in ("play", "pause", "next", "previous"):
            try:
                players = run("playerctl", "-l")
            except subprocess.CalledProcessError:
                players = ""

            if not players or "No players found" in players:
                return "No player found. Start music or a video first."

            run("playerctl", action)
            return "Media request sent. Player status: " + run(
                "playerctl", "status"
            )

        return "Unsupported control."

    except FileNotFoundError as e:
        return "Missing program: " + str(e.filename)

    except (OSError, subprocess.SubprocessError,
            ValueError, ZeroDivisionError):
        return "Could not verify the change. Check device access or media playback."
