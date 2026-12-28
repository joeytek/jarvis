"""Browser selection. Never attach to the user's personal profile."""
import os
import shutil
from pathlib import Path

def choice():
    name = os.getenv("JARVIS_BROWSER", "chrome").strip().lower()
    if name not in ("default", "chrome", "edge", "firefox", "chromium", "brave", "webkit"):
        raise ValueError("Unknown JARVIS_BROWSER. Choose default, chrome, edge, firefox, chromium, brave or webkit.")
    return name

def launch_spec(name):
    if name in ("firefox", "webkit"):
        return name, {}
    opts = {"chromium_sandbox": True}
    if name in ("chrome", "edge"):
        opts["channel"] = "chrome" if name == "chrome" else "msedge"
    elif name == "brave":
        path = os.getenv("JARVIS_BRAVE_PATH") or shutil.which("brave-browser") or shutil.which("brave")
        if not path or not Path(path).is_file():
            raise ValueError("Set JARVIS_BRAVE_PATH to the Brave executable.")
        opts["executable_path"] = path
    elif name != "chromium":
        raise ValueError("Not a managed browser.")
    return "chromium", opts
