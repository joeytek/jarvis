"""JARVIS 6.5 hybrid voice and chat for Linux Mint."""

import os, sys, re, json, time, queue, threading, subprocess, shutil, sqlite3
from pathlib import Path
import socket, ssl, http.client
from contextlib import closing

HOME = Path.home()
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import jarvis_v62 as j
from PyQt6.QtGui import QIcon
from smart_control import local_command

STORE = HOME / ".local/share/jarvis"
VOSK = STORE / "vosk-model-small-en-us-0.15"
ALAN = BASE / "speak_alan.sh"
KEY = bool(os.getenv("GEMINI_API_KEY", "").strip())
HELP = (
    "Local shortcuts: time, date, open calculator, open calendar, volume 30, brightness 40, "
    "mute, unmute, play, pause, next, previous, timer 5 (minutes), remember Hello, notes, "
    "speech on, speech off. Other questions go to local Qwen. No web access or shell commands."
)


def online():
    # A certificate-checked handshake only. No messages, audio, notes or key.
    try:
        host = "generativelanguage.googleapis.com"
        with socket.create_connection((host, 443), timeout=3) as sock:
            with ssl.create_default_context().wrap_socket(sock, server_hostname=host):
                return True
    except OSError:
        return False


def monitor(out, quit_event, locked):
    while not quit_event.is_set():
        if not locked.is_set():
            out.put(("net", online()))
        quit_event.wait(6)


def local_note(note=None):
    STORE.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = STORE / "offline.db"
    db.touch(mode=0o600, exist_ok=True)
    with closing(sqlite3.connect(db)) as con, con:
        con.execute(
            "CREATE TABLE IF NOT EXISTS memory(id INTEGER PRIMARY KEY,note TEXT)"
        )
        if note is not None:
            if not note or len(note) > 300 or j.memory_agent.SECRET.search(note):
                return "Not saved. Use a short note without secrets."
            con.execute("INSERT INTO memory(note) VALUES (?)", (note,))
            return "Saved in offline notes."
        return (
            "; ".join(
                f"{i}: {s}"
                for i, s in con.execute(
                    "SELECT id,note FROM memory ORDER BY id DESC LIMIT 40"
                )
            )
            or "No offline notes."
        )


def number(s):
    if re.fullmatch("[0-9]{1,4}", s):
        return int(s)
    words = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    numbers = {v: i for i, v in enumerate(words)}
    for i, t in enumerate(
        "twenty thirty forty fifty sixty seventy eighty ninety".split(), 2
    ):
        numbers[t] = 10 * i
        for k in range(1, 10):
            numbers[t + " " + words[k]] = 10 * i + k
    numbers["one hundred"] = 100
    return numbers.get(s.replace("-", " "))


def shortcut(text):
    t = re.sub(r"^(?:hey )?jarvis[, ]+", "", text.strip(), flags=re.I)
    s = t.lower().rstrip(".!?")
    if s == "help":
        return HELP
    if s == "notes":
        return local_note()
    if s.startswith("remember "):
        return local_note(t[9:].strip())
    if re.fullmatch(
        r"(?:(?:open|launch|start) (?:the )?(?:calculator|calendar|text editor|vs code)|time|date|what time is it|tell me the time|what is the date)",
        s,
    ):
        return local_command(s) or "Application unavailable."
    s = {
        "pause music": "pause",
        "play music": "play",
        "next track": "next",
        "previous track": "previous",
    }.get(s, s)
    if s in ("play", "pause", "mute", "unmute", "previous", "next"):
        return j.control(s)
    m = re.fullmatch(
        r"(?:set )?(?:the )?(volume|brightness) (?:to )?(.+?)(?: percent|%)?", s
    )
    if m:
        return j.control(m[1], number(m[2]))
    m = re.fullmatch(r"(?:set a )?timer (?:for )?(.+?)(?: minutes?)?", s)
    if m:
        n = number(m[1])
        if not n:
            return "Try timer 5 for five minutes."
        if not shutil.which("notify-send"):
            return "Install libnotify-bin for timers."
        return j.memory_agent.timer(n, "Time is up")


def ask_local(text, history):
    question = {"role": "user", "content": text}
    data = {
        "model": "qwen2.5:0.5b",
        "stream": False,
        "keep_alive": "2m",
        "options": {"num_ctx": 1536, "num_predict": 160, "num_thread": 2},
        "messages": [
            {
                "role": "system",
                "content": "You are Jarvis offline. Give brief answers. You cannot perform actions, browse or see the screen. Never claim you did. Suggest typing help for shortcuts.",
            },
            *history[-4:],
            question,
        ],
    }
    with closing(http.client.HTTPConnection("127.0.0.1", 11434, timeout=75)) as c:
        c.request(
            "POST",
            "/api/chat",
            json.dumps(data).encode(),
            {"Content-Type": "application/json"},
        )
        r = c.getresponse()
        if r.status != 200:
            raise RuntimeError(f"Ollama HTTP {r.status}. Check ollama list.")
        reply = json.load(r)["message"]["content"].strip()
    if not reply:
        raise RuntimeError("Empty Qwen response")
    history[:] = (history + [question, {"role": "assistant", "content": reply}])[-4:]
    return reply


def worker(fn, *args):
    threading.Thread(target=fn, args=args, daemon=True).start()


class Hybrid(j.Window):
    def __init__(self, testing=False):
        self.inbox = queue.SimpleQueue()
        self.quit_event = threading.Event()
        self.locked = threading.Event()
        self.has_key = KEY
        self.link = None if KEY else False
        self.until = 0.0
        self.user_ended = False
        self.online_mode = False
        self.local_state = ""
        self.local_history = []
        self.voice_model = None
        self.speech = True
        self.level = 0.0
        self.stop_rec = threading.Event()
        self.cancel = threading.Event()
        self.speaker = None
        self.try_local_mic = False
        self.first = True
        self.testing = testing
        self.hands = False
        self.dialogue = False
        self.next_listen = 0.0
        self.standby = False
        self.wake_stop = threading.Event()
        self.pending = ""
        self.watch_enabled = False
        super().__init__(preview=True)
        self.preview = False
        self.setWindowTitle("JARVIS 6.5 | Hybrid")
        for lbl in self.findChildren(j.QLabel):
            if lbl.text() == "Gemini Live":
                lbl.setText("Gemini / Alan")
            if lbl.text().strip() == "/  6.4":
                lbl.setText(" /  6.5")
        self.pin_local = j.QCheckBox("Stay offline")
        self.layout().itemAt(0).layout().insertWidget(3, self.pin_local)
        self.pin_local.toggled.connect(self.lock_local)
        self.hands_box = j.QCheckBox("Hey Jarvis • offline")
        self.hands_box.setToolTip(
            "Locally monitor for Hey Jarvis or Hey Computer when offline. End turns this off."
        )
        self.layout().itemAt(self.layout().count() - 1).layout().insertWidget(
            0, self.hands_box
        )
        self.hands_box.setChecked(
            self.prefs.value("offlineHandsFree", False, type=bool) and not testing
        )
        self.hands = self.hands_box.isChecked()
        self.hands_box.toggled.connect(self.set_hands)
        self.watch_enabled = not testing
        self.clear()
        self.add(
            "system",
            "Auto mode. Gemini receives online requests and online notes. Local conversations stay separate. Type help offline.",
        )
        if not KEY:
            self.add("system", "No Gemini key loaded. Offline mode is available.")
        if KEY and not testing:
            worker(monitor, self.inbox, self.quit_event, self.locked)
        self.update_ui()

    def lock_local(self, on):
        if on:
            self.locked.set()
            self.link = False
            self.first = False
            self.wake.setChecked(False)
            self.try_local_mic = False
            self.cancel_turn()
            j.BROWSER.stop()
        else:
            self.locked.clear()
            self.link = None if self.has_key else False
            self.until = 0
        self.route()

    def route(self):
        cloud = bool(
            self.has_key
            and self.link
            and not self.locked.is_set()
            and time.monotonic() >= self.until
        )
        if not cloud and self.online_mode:
            self.online_mode = False
            if self.call:
                self.try_local_mic = bool(
                    self.call.mic and not self.locked.is_set() and not self.user_ended
                )
                self.call.end()
            self.add(
                "system",
                "Switched to local mode. Repeat unfinished requests. They are never replayed automatically.",
            )
        if cloud and not self.online_mode:
            # Never submit an offline draft, local recording or recognizer output to Google.
            if self.standby:
                self.wake_stop.set()
                return
            if (
                self.local_state
                or self.entry.text()
                or self.call
                or self.try_local_mic
                or self.pending
            ):
                return
            self.dialogue = False
            self.online_mode = True
            self.add(
                "system",
                "Gemini available for new requests. Local history stays offline.",
            )
            if self.first and self.greeting.isChecked() and not self.testing:
                self.greet()
        if self.link is not None:
            self.first = False

    def begin(self, first="", mic=False):
        if self.online_mode:
            self.user_ended = False
            super().begin(first, mic)
        elif mic and not self.local_state and not self.call:
            self.toggle_mic()

    def approve(self, command, answer):
        if not self.online_mode or not self.call or self.call.stop:
            if not answer.done():
                answer.set_result(False)
            return
        super().approve(command, answer)

    def request_screen(self, *args):
        if self.online_mode:
            super().request_screen(*args)
        else:
            self.add("system", "Screen analysis needs Gemini.")

    def set_hands(self, on):
        self.hands = on
        if not self.testing:
            self.prefs.setValue("offlineHandsFree", on)
        self.dialogue = False
        self.wake_stop.set()
        if not on and self.local_state in ("Starting mic", "Listening"):
            self.cancel.set()
            self.stop_rec.set()
        if on:
            self.add(
                "system",
                "Offline wake enabled. Say Hey Jarvis and pause. Stop listening returns to standby. End disables the mic.",
            )

    def standby_worker(self):
        # Use the unrestricted model so ordinary background speech isn't forced into a wake phrase.
        phrase = error = ""
        try:
            import vosk, sounddevice as sd

            if not (VOSK / "am/final.mdl").is_file():
                raise RuntimeError("Install the Vosk model following README.md")
            if self.voice_model is None:
                self.voice_model = vosk.Model(str(VOSK))
            if self.wake_stop.is_set():
                return
            rate = int(sd.query_devices(kind="input")["default_samplerate"])
            rec = vosk.KaldiRecognizer(self.voice_model, rate)
            with sd.RawInputStream(samplerate=rate, channels=1, dtype="int16") as mic:
                self.inbox.put(("armed", None))
                while not self.wake_stop.is_set():
                    data = bytes(mic.read(rate // 10)[0])
                    if rec.AcceptWaveform(data):
                        words = json.loads(rec.Result()).get("text", "").lower().strip()
                        if re.match(r"^hey (?:jarvis|computer)(?: |$)", words):
                            phrase = words
                            break
        except Exception as e:
            error = str(e) or type(e).__name__
        finally:
            self.inbox.put(("standby_end", (phrase, error)))

    def standby_result(self, phrase, error):
        self.standby = False
        self.armed = False
        aborted = self.wake_stop.is_set()
        if error and not aborted:
            self.hands_box.setChecked(False)
            self.add("error", "Wake microphone disabled: " + error)
        if self.pending:
            text, self.pending = self.pending, ""
            self.start_local(text)
        elif (
            not aborted
            and self.hands
            and phrase
            and not self.online_mode
            and not self.entry.text()
        ):
            words = " ".join(phrase.split()[2:])
            self.dialogue = True
            self.add("system", "Wake phrase heard. Listening locally.")
            if words:
                self.voice_turn(words)
            else:
                j.QApplication.beep()
                self.next_listen = time.monotonic() + 0.25

    def voice_turn(self, words):
        normal = words.strip().lower().rstrip(".!?")
        if normal in (
            "stop listening",
            "go to sleep",
            "goodbye",
            "goodbye jarvis",
            "thank you jarvis",
        ):
            self.dialogue = False
            self.add(
                "system", "Back on standby." if self.hands else "Listening stopped."
            )
        elif normal in (
            "turn off microphone",
            "turn off the microphone",
            "disable wake word",
        ):
            self.end()
        elif normal in ("hey jarvis", "hey computer") and self.hands:
            self.dialogue = True
        else:
            words = re.sub(r"^hey (?:jarvis|computer) ", "", words, flags=re.I)
            self.start_local(words)

    def auto_listen(self):
        if not self.watch_enabled or self.quit_event.is_set():
            return
        eligible = (
            self.hands
            and not self.online_mode
            and not self.call
            and self.link is not None
            and not self.waker
            and not self.local_state
            and not self.entry.text()
            and not self.capturing
            and not self.analyzing
            and not self.pending
        )
        if not eligible:
            if self.standby:
                self.wake_stop.set()
            return
        if self.standby or time.monotonic() < self.next_listen:
            return
        if self.dialogue:
            self.toggle_mic()
        else:
            self.armed = False
            self.standby = True
            self.wake_stop.clear()
            worker(self.standby_worker)

    def send(self):
        if self.online_mode:
            if self.call and self.call.stop:
                self.add("system", "Session closing. Your message is still in the box.")
                return
            return super().send()
        text = self.entry.text().strip()
        if not text:
            return
        if self.local_state or self.call:
            self.add(
                "system",
                "Wait for the current turn to finish. Your text is still in the box.",
            )
            return
        if self.pending:
            return
        self.entry.clear()
        self.dialogue = False
        if self.standby:
            self.pending = text
            self.wake_stop.set()
        else:
            self.start_local(text)

    def start_local(self, text):
        self.stop_wake()
        self.wake.setChecked(False)
        self.pages.setCurrentIndex(0)
        self.add("break", "")
        self.add("you", text)
        self.local_state = "Thinking"
        self.cancel.clear()
        worker(self.answer, text)

    def answer(self, text):
        try:
            if text.lower() in ("speech on", "speech off"):
                self.speech = text.lower() == "speech on"
                self.inbox.put(("answer", text))
                return
            result = shortcut(text)
            if result is None:
                result = ask_local(text, self.local_history)
            if self.cancel.is_set():
                return
            self.inbox.put(("answer", result))
            if self.speech and text.lower().rstrip(".!?") not in ("notes", "help"):
                self.inbox.put(("phase", "Speaking"))
                cmd = (
                    ["bash", str(ALAN)]
                    if ALAN.exists()
                    else ["espeak-ng", "-v", "en-gb", "--stdin"]
                )
                self.speaker = subprocess.Popen(
                    cmd, stdin=subprocess.PIPE, text=True, start_new_session=True
                )
                try:
                    self.speaker.communicate(result[:600], timeout=100)
                except subprocess.TimeoutExpired:
                    self.stop_audio()
                    raise
                if self.speaker.returncode and not self.cancel.is_set():
                    self.inbox.put(
                        (
                            "warn",
                            "Check Alan playback. The helper may have used eSpeak.",
                        )
                    )
        except Exception as e:
            self.inbox.put(("warn", f"Local error: {e}. Type help for shortcuts."))
        finally:
            self.speaker = None
            self.inbox.put(("done", None))

    def stop_audio(self):
        p = self.speaker
        if p and p.poll() is None:
            try:
                os.killpg(p.pid, 15)
            except OSError:
                pass

    def toggle_mic(self):
        if self.online_mode:
            return super().toggle_mic()
        if self.standby:
            self.wake_stop.set()
            self.dialogue = True
            self.next_listen = 0
            return
        if self.local_state in ("Starting mic", "Listening"):
            self.dialogue = False
            self.stop_rec.set()
            return
        if self.call or self.local_state:
            return
        if self.entry.text():
            self.add("system", "Send or clear your draft first.")
            return
        self.wake.setChecked(False)
        self.stop_wake()
        self.cancel.clear()
        self.stop_rec.clear()
        self.dialogue = self.hands
        self.local_state = "Starting mic"
        worker(self.listen)

    def listen(self):
        words = ""
        try:
            import vosk, sounddevice as sd

            if not (VOSK / "am/final.mdl").is_file():
                raise RuntimeError("Install the Vosk model following README.md")
            if self.voice_model is None:
                self.voice_model = vosk.Model(str(VOSK))
            rate = int(sd.query_devices(kind="input")["default_samplerate"])
            rec = vosk.KaldiRecognizer(self.voice_model, rate)
            with sd.RawInputStream(samplerate=rate, channels=1, dtype="int16") as mic:
                self.inbox.put(("phase", "Listening"))
                for _ in range(150 if self.dialogue else 100):
                    if self.stop_rec.is_set():
                        break
                    block = bytes(mic.read(rate // 10)[0])
                    self.level = min(1.0, j.Live.rms(block) / 3400)
                    if rec.AcceptWaveform(block):
                        words = json.loads(rec.Result()).get("text", "")
                        if words:
                            break
            if not words:
                words = json.loads(rec.FinalResult()).get("text", "")
        except Exception as e:
            self.inbox.put(
                ("warn", f"Local mic: {e}. Check Vosk and your audio input.")
            )
        finally:
            self.level = 0
            self.inbox.put(("heard", words))

    def end(self):
        if not self.online_mode and hasattr(self, "hands_box"):
            self.hands_box.setChecked(False)
        self.cancel_turn()

    def cancel_turn(self):
        self.pending = ""
        self.wake_stop.set()
        self.dialogue = False
        self.user_ended = True
        self.try_local_mic = False
        self.cancel.set()
        self.stop_rec.set()
        self.stop_audio()
        super().end()

    def escape(self):
        if self.local_state or self.standby or self.dialogue:
            self.end()
        else:
            super().escape()

    def update_ui(self):
        old = self.call
        had_mic = bool(old and (old.mic or getattr(self, "last_mic", False)))
        super().update_ui()
        if old and not self.call and not self.user_ended and self.online_mode:
            self.until = time.monotonic() + 45
            self.try_local_mic = had_mic and not self.locked.is_set()
        self.last_mic = bool(self.call and self.call.mic)
        while not self.inbox.empty():
            kind, value = self.inbox.get_nowait()
            if kind == "net" and not self.locked.is_set():
                if value and self.link is False:
                    self.until = 0
                self.link = value
            elif kind == "armed":
                self.armed = True
            elif kind == "standby_end":
                self.standby_result(*value)
            elif kind == "phase":
                self.local_state = value
            elif kind == "answer":
                self.add("jarvis", value)
            elif kind == "warn":
                self.add("error", value)
            elif kind == "done":
                self.local_state = ""
                self.next_listen = time.monotonic() + 0.45
            elif kind == "heard":
                self.local_state = ""
                if not self.cancel.is_set():
                    if value:
                        self.voice_turn(value)
                    else:
                        self.dialogue = False
                        self.add(
                            "system",
                            "Back on standby."
                            if self.hands
                            else "No speech detected. Tap Talk to retry.",
                        )
        self.route()
        if self.try_local_mic and not self.call:
            self.try_local_mic = False
            self.toggle_mic()
        if hasattr(self, "hands_box"):
            self.hands_box.setVisible(not self.online_mode)
            self.wake.setVisible(self.online_mode)
        self.auto_listen()
        if not self.online_mode:
            phase = self.local_state or ("Checking" if self.link is None else "Offline")
            self.connection.setText(
                "LOCAL / " + phase.upper() if self.local_state else phase.upper()
            )
            self.source.setText("VOSK / ALAN" if self.local_state else "QWEN / LOCAL")
            self.core.state = phase.upper()
            self.core.level = max(self.core.level, self.level)
            rec = self.local_state in ("Listening", "Starting mic")
            self.mic.setEnabled(not self.call and (rec or not self.local_state))
            self.mic.setChecked(rec)
            self.mic.setText("Stop" if rec else "Talk")
            self.end_btn.setEnabled(bool(self.local_state or self.call or self.waker))
            self.screen_btn.setEnabled(False)
            self.wake.setEnabled(False)
            if self.wake.isChecked():
                self.wake.setChecked(False)
            info = "Local mode • Talk for one request or type help. Offline notes stay separate."
            if self.link is None:
                info = "Checking Gemini availability. Requests are local until ONLINE appears."
            elif self.link and self.entry.text():
                info = "This draft stays local. Clear or submit it to return online."
            elif self.link and time.monotonic() < self.until:
                info = "Gemini disconnected. Using local mode for 45 seconds."
            if self.hands:
                self.end_btn.setEnabled(True)
                if self.standby:
                    self.connection.setText("WAKE ON" if self.armed else "STARTING")
                    self.source.setText("LOCAL MIC")
                    info = "Say Hey Jarvis and pause, or say Hey Computer. End turns off wake detection."
                elif self.local_state == "Listening":
                    info = "Listening locally. Say stop listening for standby, or turn off microphone to disable."
                elif self.local_state in ("Thinking", "Speaking"):
                    info = "Mic paused. Wait for LISTENING before your next question."
                elif self.entry.text():
                    info = "Wake paused while you type."
            self.notice.setText(info)
        else:
            self.screen_btn.setEnabled(not self.analyzing)
            if not self.call:
                self.connection.setText("ONLINE")
                self.notice.setText(
                    "New requests use Gemini Live. Start mic to stream audio. Stay offline keeps requests local."
                )

    def closeEvent(self, e):
        self.quit_event.set()
        self.wake_stop.set()
        if hasattr(self, "hands_box"):
            self.hands_box.blockSignals(True)
        super().closeEvent(e)


if __name__ == "__main__":
    app = j.QApplication(["jarvis62"])
    app.setApplicationName("jarvis62")
    app.setDesktopFileName("jarvis62")
    app.setWindowIcon(QIcon(str(BASE / "jarvis.png")))
    app.setStyleSheet(j.STYLE)
    check = "--check" in sys.argv
    window = Hybrid(testing=check)
    if check:
        from google.genai import types

        types.LiveConnectConfig(**j.config())
        import vosk, sounddevice

        if not (VOSK / "am/final.mdl").is_file():
            print("Offline voice needs the Vosk model. See README.")
        if not (HOME / "jarvis-voices/alan.onnx").is_file():
            print("Alan not installed. Offline speech uses eSpeak NG.")
        window.setAttribute(j.Qt.WidgetAttribute.WA_DontShowOnScreen)
        window.show()
        app.processEvents()
        assert not window.grab().isNull()
        window.close()
        print(
            "Hybrid HUD check passed.",
            "Gemini key loaded." if KEY else "No key: local only.",
        )
    else:
        window.show()
        sys.exit(app.exec())
