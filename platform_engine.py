import platform
import shutil
import subprocess
import webbrowser
from pathlib import Path

import psutil

SYSTEM = platform.system()

IS_WINDOWS = SYSTEM == "Windows"
IS_LINUX = SYSTEM == "Linux"
IS_MAC = SYSTEM == "Darwin"


def system_info():
    return {
        "OS": SYSTEM,
        "Version": platform.release(),
        "Architecture": platform.machine(),
        "Processor": platform.processor() or "Unknown",
        "RAM": f"{psutil.virtual_memory().total / (1024**3):.1f} GB",
        "CPU Cores": psutil.cpu_count(logical=True)
    }


def get_stats():

    battery = psutil.sensors_battery()

    return {
        "cpu": psutil.cpu_percent(interval=None),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage(str(Path.home())).percent,
        "battery": battery.percent if battery else None
    }


LINUX_APPS = {
    "calendar": "gnome-calendar",
    "calculator": "gnome-calculator",
    "chrome": "google-chrome",
    "firefox": "firefox",
    "terminal": "gnome-terminal",
    "text editor": "xed",
    "vs code": "code",
    "spotify": "spotify"
}


WINDOWS_APPS = {
    "calculator": "calc.exe",
    "text editor": "notepad.exe",
    "terminal": "cmd.exe",
    "file explorer": "explorer.exe",
    "chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "vs code": "Code.exe",
    "spotify": "Spotify.exe"
}


WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chatgpt.com",
    "whatsapp": "https://web.whatsapp.com",
    "google calendar": "https://calendar.google.com"
}


def open_app(name):

    name = name.lower().strip()

    if name in WEBSITES:
        return webbrowser.open(WEBSITES[name])

    if IS_WINDOWS:

        if name == "calendar":
            return webbrowser.open(
                WEBSITES["google calendar"]
            )

        apps = WINDOWS_APPS

    elif IS_LINUX:
        apps = LINUX_APPS

    else:
        return False

    if name not in apps:
        return False

    executable = shutil.which(apps[name])

    if executable is None:
        return False

    try:

        subprocess.Popen(
            [executable],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        return True

    except OSError:
        return False


if __name__ == "__main__":

    print("=" * 45)
    print(" JARVIS V5 CROSS-PLATFORM ENGINE")
    print("=" * 45)

    for key, value in system_info().items():
        print(f"{key}: {value}")

    print()
    print("LIVE SYSTEM MONITORING")
    print("-" * 45)

    psutil.cpu_percent(interval=0.2)

    import time
    time.sleep(0.5)

    for key, value in get_stats().items():
        result = f"{value}%" if value is not None else "N/A"
        print(f"{key.upper()}: {result}")

    print()
    print("Windows detected:", IS_WINDOWS)
    print("Linux detected:", IS_LINUX)
    print("macOS detected:", IS_MAC)

    print()
    print("System monitoring test completed.")
