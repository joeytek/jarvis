import tkinter as tk
import subprocess
import threading
import queue
import signal
import os
import time
import io
import wave
import base64
import math
from array import array
from collections import deque
from pathlib import Path


def install_conversation(
    root, state, button, say,
    history, see, start
):

    events = queue.Queue()

    continuous = tk.BooleanVar(value=False)
    wake_enabled = tk.BooleanVar(value=True)

    session = {
        "active": False,
        "waiting": False,
        "waker": None,
        "recording": None,
        "generation": 0,
        "resume": 0,
        "closed": False
    }

    folder = Path(__file__).resolve().parent

    python_voice = (
        Path.home() / "jarvis-voice/bin/python"
    )

    def checkbox(text, variable, command):
        widget = tk.Checkbutton(
            root,
            text=text,
            variable=variable,
            command=command,
            bg="#020b14",
            fg="#00eaff",
            activebackground="#020b14",
            activeforeground="white",
            selectcolor="#0a2233",
            font=("Ubuntu", 10),
            highlightthickness=0
        )
        widget.pack()
        return widget

    def terminate(proc):
        if proc is None:
            return

        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass

        try:
            proc.wait(timeout=0.4)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()

    def speaking():
        proc = state.get("speaker")
        return proc is not None and proc.poll() is None

    def stop_wake():
        proc = session["waker"]
        session["waker"] = None
        terminate(proc)

    def wake_reader(proc):
        try:
            for line in proc.stdout:
                if line.strip() == "WAKE":
                    events.put(("wake", proc, None))
        finally:
            events.put(("wake_exit", proc, None))

    def start_wake():
        if session["closed"]:
            return

        if not wake_enabled.get():
            return

        if session["waker"] is not None:
            return

        if state.get("busy") or speaking():
            return

        if session["active"] or session["waiting"]:
            return

        try:
            proc = subprocess.Popen(
                [
                    str(python_voice),
                    str(folder / "wake.py")
                ],
                stdout=subprocess.PIPE,
                text=True,
                start_new_session=True
            )

            session["waker"] = proc

            threading.Thread(
                target=wake_reader,
                args=(proc,),
                daemon=True
            ).start()

        except Exception as error:
            wake_enabled.set(False)
            say("Wake word error: " + str(error))

    def standby():
        session["active"] = False
        session["waiting"] = False
        session["resume"] = 0
        state["conversation_turn"] = False

        button.config(text="Talk")

    def microphone_worker(proc, generation):

        frames = bytearray()
        prebuffer = deque(maxlen=10)

        started = False
        loud_frames = 0
        silent_frames = 0
        total_frames = 0

        threshold = 450

        try:
            while True:

                data = proc.stdout.read(1280)

                if not data:
                    break

                total_frames += 1

                samples = array("h", data)

                energy = math.sqrt(
                    sum(x*x for x in samples)
                    / max(1, len(samples))
                )

                if generation == session["generation"]:
                    state["mic_level"] = min(1.0, max(0.0, (energy - 60) / 1200))

                if not started:

                    prebuffer.append(data)

                    if energy > threshold:
                        loud_frames += 1
                    else:
                        loud_frames = max(
                            0, loud_frames - 1
                        )

                    if loud_frames >= 3:
                        started = True

                        for chunk in prebuffer:
                            frames.extend(chunk)

                    elif total_frames >= 200:
                        break

                else:

                    frames.extend(data)

                    if energy < threshold:
                        silent_frames += 1
                    else:
                        silent_frames = 0

                    if silent_frames >= 16:
                        break

                if total_frames >= 750:
                    break

            if started and len(frames) >= 6400:

                buffer = io.BytesIO()

                with wave.open(buffer, "wb") as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(16000)
                    wav.writeframes(frames)

                audio = base64.b64encode(
                    buffer.getvalue()
                ).decode()

                events.put(
                    ("audio", generation, audio)
                )

            elif total_frames == 0:

                events.put((
                    "error",
                    generation,
                    "Microphone unavailable. Check input settings."
                ))

            else:

                events.put((
                    "silence",
                    generation,
                    None
                ))

        except Exception as error:

            events.put((
                "error",
                generation,
                str(error)
            ))

        finally:

            terminate(proc)

    def record():

        if state.get("busy") or speaking():
            return

        if session["recording"] is not None:
            return

        stop_wake()

        try:

            proc = subprocess.Popen(
                [
                    "arecord",
                    "-q",
                    "-t", "raw",
                    "-f", "S16_LE",
                    "-r", "16000",
                    "-c", "1",
                    "-d", "30"
                ],
                stdout=subprocess.PIPE,
                start_new_session=True
            )

        except Exception as error:
            standby()
            say("Microphone error: " + str(error))
            return

        session["generation"] += 1

        generation = session["generation"]

        session["recording"] = proc
        session["waiting"] = False
        session["resume"] = 0

        state["rec"] = proc
        state["busy"] = True

        button.config(text="Stop and send")

        say("JARVIS: Listening...")

        threading.Thread(
            target=microphone_worker,
            args=(proc, generation),
            daemon=True
        ).start()

    def talk():

        proc = session["recording"]

        if proc is not None:

            try:
                proc.send_signal(signal.SIGINT)
            except ProcessLookupError:
                pass

            return

        if state.get("busy") or speaking():
            return

        session["active"] = continuous.get()

        record()

    def cancel(event=None):

        proc = session["recording"]

        if proc is not None:

            session["generation"] += 1

            session["recording"] = None

            terminate(proc)

            state["rec"] = None
            state["mic_level"] = 0.0
            state["busy"] = False

            say("JARVIS: Recording cancelled.")

        if session["active"] or session["waiting"]:
            say("JARVIS: Returning to standby.")

        standby()

    def submit_audio(audio):

        state["audio"] = audio

        state["conversation_turn"] = (
            session["active"]
            and continuous.get()
        )

        say("You: (voice command)")

        del history[:-10]

        history.append({
            "role": "user",
            "content": (
                "Listen to the attached audio. "
                "Answer naturally and concisely. "
                "Use the conversation history for context. "
                "If I say stop listening, goodbye, "
                "or go to sleep, respond with "
                "type none and say exactly "
                "Standing by. "
                "If speech is unclear, ask me to repeat."
            )
        })

        state["busy"] = True

        if see.get():
            root.withdraw()

        root.after(600 if see.get() else 1, start)

    def reply_finished(text):

        requested = state.pop(
            "conversation_turn", False
        )

        if not requested:
            return

        normalized = str(text).lower().strip()
        normalized = normalized.rstrip(".!?")

        if normalized == "standing by":
            standby()
            return

        if continuous.get() and session["active"]:
            session["waiting"] = True
            session["resume"] = 0
        else:
            standby()

    def reply_failed():
        standby()

    state["reply_finished"] = reply_finished
    state["reply_failed"] = reply_failed

    def process_events():

        if session["closed"]:
            return

        while not events.empty():

            kind, source, data = events.get_nowait()

            if kind == "wake":

                if source is not session["waker"]:
                    continue

                if (
                    wake_enabled.get()
                    and not state.get("busy")
                    and not speaking()
                ):

                    session["active"] = continuous.get()

                    root.bell()

                    record()

            elif kind == "wake_exit":

                if source is session["waker"]:

                    session["waker"] = None
                    wake_enabled.set(False)

                    say(
                        "JARVIS: Wake listener stopped. "
                        "Check your microphone."
                    )

            elif source == session["generation"]:

                session["recording"] = None

                state["rec"] = None
                state["mic_level"] = 0.0

                button.config(text="Talk")

                if kind == "audio":

                    submit_audio(data)

                elif kind == "silence":

                    state["busy"] = False

                    standby()

                    say("JARVIS: Standing by.")

                elif kind == "error":

                    state["busy"] = False

                    standby()

                    say("Microphone error: " + str(data))

        if speaking() or state.get("busy"):

            if session["waker"] is not None:
                stop_wake()

        elif session["waiting"]:

            if not continuous.get():

                standby()

            elif session["resume"] == 0:

                session["resume"] = (
                    time.monotonic() + 0.35
                )

            elif time.monotonic() >= session["resume"]:

                record()

        elif not session["active"]:

            start_wake()

        root.after(100, process_events)

    def wake_changed():

        if wake_enabled.get():
            start_wake()
        else:
            stop_wake()

    def continuous_changed():

        if continuous.get():

            say(
                "JARVIS: Continuous conversation enabled. "
                "Say Hey Jarvis or press Talk."
            )

        else:

            cancel()

            say(
                "JARVIS: Continuous conversation disabled."
            )

    def close():

        session["closed"] = True
        session["generation"] += 1

        stop_wake()

        terminate(session["recording"])

        root.destroy()

    button.config(command=talk)

    checkbox(
        "Listen for Hey Jarvis",
        wake_enabled,
        wake_changed
    )

    checkbox(
        "Continuous conversation",
        continuous,
        continuous_changed
    )

    root.bind("<Escape>", cancel, add="+")

    root.protocol("WM_DELETE_WINDOW", close)

    root.after(1000, process_events)
