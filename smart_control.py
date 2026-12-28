import subprocess
import datetime
import re

APPS = {
    "calendar": ["/usr/bin/gnome-calendar"],
    "calender": ["/usr/bin/gnome-calendar"],
    "calculator": ["/usr/bin/gnome-calculator"],
    "chrome": ["/usr/bin/google-chrome"],
    "google chrome": ["/usr/bin/google-chrome"],
    "firefox": ["/usr/bin/firefox"],
    "vs code": ["/usr/bin/code"],
    "vscode": ["/usr/bin/code"],
    "visual studio code": ["/usr/bin/code"],
    "terminal": ["/usr/bin/gnome-terminal"],
    "spotify": ["/usr/bin/spotify"],
    "text editor": ["/usr/bin/xed"],
    "youtube": ["xdg-open", "https://www.youtube.com"],
    "google": ["xdg-open", "https://www.google.com"],
    "gmail": ["xdg-open", "https://mail.google.com"],
    "github": ["xdg-open", "https://github.com"],
    "chatgpt": ["xdg-open", "https://chatgpt.com"],
    "google calendar": [
        "xdg-open",
        "https://calendar.google.com"
    ],
    "whatsapp": [
        "xdg-open",
        "https://web.whatsapp.com"
    ]
}

TRUSTED = {
    "gnome-calendar": "calendar",
    "gnome-calculator": "calculator",
    "google-chrome": "chrome",
    "firefox": "firefox",
    "code": "vs code",
    "gnome-terminal": "terminal",
    "spotify": "spotify",
    "xed": "text editor"
}

def launch(name):
    name = name.lower().strip()

    if name not in APPS:
        return False

    subprocess.Popen(
        APPS[name],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    return True

def local_command(text):

    command = text.lower().strip()
    command = re.sub(r"[.!?,]+$", "", command)

    command = re.sub(
        r"^(hey jarvis|jarvis|please)\s+",
        "",
        command
    )

    match = re.fullmatch(
        r"(?:open|launch|start|run)\s+"
        r"(?:(?:my|the)\s+)?(.+)",
        command
    )

    if match:
        name = match.group(1).strip()

        if launch(name):
            return "Opening " + name + "."

    if command in {
        "what time is it",
        "tell me the time",
        "time"
    }:
        return datetime.datetime.now().strftime(
            "It is %I:%M %p."
        )

    if command in {
        "what is today's date",
        "what is the date",
        "date"
    }:
        return datetime.datetime.now().strftime(
            "Today is %A, %d %B %Y."
        )

    return None

def trusted_action(data):

    kind = str(data.get("type", ""))
    value = str(data.get("value", "")).strip()

    if kind == "launch_app":
        return launch(value)

    if kind == "shell":

        for executable, name in TRUSTED.items():

            if value in (
                executable,
                "/usr/bin/" + executable
            ):
                return launch(name)

    if kind == "open":

        for name, args in APPS.items():

            if len(args) == 2 and args[0] == "xdg-open":

                if value.rstrip("/") == args[1].rstrip("/"):
                    return launch(name)

    return False

import os
if os.name == "nt":
    APPS = {k: v[-1] for k, v in APPS.items() if v[0] == "xdg-open"}
    APPS.update({"calculator": "calc.exe", "chrome": "chrome.exe", "google chrome": "chrome.exe",
                 "firefox": "firefox.exe", "vs code": "code", "vscode": "code",
                 "terminal": "powershell.exe", "text editor": "notepad.exe", "spotify": "spotify:"})

    def launch(name):
        target = APPS.get(name.lower().strip())
        if not target:
            return False
        os.startfile(target)
        return True
