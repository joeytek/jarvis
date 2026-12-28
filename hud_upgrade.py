import tkinter as tk
import math
import time
import shutil
from pathlib import Path

BG = "#020b14"
CYAN = "#00eaff"
DIM = "#18506a"
WHITE = "#e0faff"
GREEN = "#00ffac"
ORANGE = "#ffae42"

previous_cpu = None
stats = [None, None, None, None]

def system_stats():
    global previous_cpu, stats

    try:
        data = list(map(int, Path("/proc/stat").read_text()
                        .splitlines()[0].split()[1:9]))

        total = sum(data)
        idle = data[3] + data[4]

        if previous_cpu:
            dt = total - previous_cpu[0]
            di = idle - previous_cpu[1]
            if dt:
                stats[0] = 100 * (1 - di / dt)

        previous_cpu = (total, idle)

        mem = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            parts = line.split()
            mem[parts[0].strip(":")] = int(parts[1])

        stats[1] = 100 * (
            1 - mem["MemAvailable"] / mem["MemTotal"]
        )

        disk = shutil.disk_usage(Path.home())
        stats[2] = disk.used / disk.total * 100

        stats[3] = None
        for battery in Path("/sys/class/power_supply").glob("BAT*"):
            capacity = battery / "capacity"
            if capacity.exists():
                stats[3] = int(capacity.read_text().strip())
                break

    except Exception:
        pass


def install_hud(root, hud, log, entry, state, button):

    root.title("JARVIS | Personal AI Assistant")
    root.geometry("1000x760")
    root.minsize(700, 550)
    root.configure(bg=BG)

    hud.configure(
        bg=BG,
        height=350,
        highlightthickness=0
    )

    hud.pack_configure(fill="x")

    log.configure(
        bg="#061522",
        fg="#bcefff",
        insertbackground=CYAN,
        font=("Ubuntu", 12),
        relief="flat",
        padx=18,
        pady=12,
        height=8,
        highlightthickness=1,
        highlightbackground=DIM
    )

    log.pack_configure(padx=18, pady=5)

    entry.configure(
        bg="#0a2233",
        fg=WHITE,
        insertbackground=CYAN,
        font=("Ubuntu", 14),
        relief="flat",
        highlightthickness=1,
        highlightbackground=DIM,
        highlightcolor=CYAN
    )

    entry.pack_configure(
        padx=18,
        pady=10,
        ipady=10
    )

    button.configure(
        bg=CYAN,
        fg=BG,
        font=("Ubuntu", 12, "bold"),
        activebackground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=35,
        pady=7
    )

    for widget in root.winfo_children():
        if isinstance(widget, tk.Checkbutton):
            widget.configure(
                bg=BG,
                fg=CYAN,
                activebackground=BG,
                activeforeground=WHITE,
                selectcolor="#0a2233",
                font=("Ubuntu", 10),
                highlightthickness=0,
                cursor="hand2"
            )

    fullscreen = [False]

    def toggle(event=None):
        fullscreen[0] = not fullscreen[0]
        root.attributes("-fullscreen", fullscreen[0])

    def escape(event=None):
        fullscreen[0] = False
        root.attributes("-fullscreen", False)

    root.bind("<F11>", toggle)
    root.bind("<Escape>", escape)

    def refresh_stats():
        system_stats()
        root.after(1000, refresh_stats)

    refresh_stats()

    def draw():

        hud.delete("all")

        w = max(hud.winfo_width(), 700)
        h = max(hud.winfo_height(), 300)

        cx = w / 2
        cy = h / 2 + 3

        radius = min(h * 0.355, w * 0.17)

        t = time.monotonic()

        if state.get("rec"):
            color = GREEN
            status = "LISTENING"
            speed = 65

        elif state.get("busy"):
            color = ORANGE
            status = "THINKING"
            speed = 100

        elif state.get("speaker") and state["speaker"].poll() is None:
            color = "#bb99ff"
            status = "SPEAKING"
            speed = 55

        else:
            color = CYAN
            status = "ONLINE"
            speed = 18

        def text(x, y, value, size=10, ink=CYAN):
            hud.create_text(
                x, y,
                text=value,
                fill=ink,
                font=("DejaVu Sans Mono", size, "bold")
            )

        def circle(r, ink, width=1):
            hud.create_oval(
                cx-r, cy-r,
                cx+r, cy+r,
                outline=ink,
                width=width
            )

        # Background grid
        for x in range(0, int(w), 38):
            hud.create_line(x, 0, x, h, fill="#061928")

        for y in range(0, int(h), 38):
            hud.create_line(0, y, w, y, fill="#061928")

        # Header
        text(95, 22, "J.A.R.V.I.S", 14, WHITE)

        text(
            w - 95, 22,
            time.strftime("%H:%M:%S"),
            15, WHITE
        )

        text(
            w - 95, 44,
            time.strftime("%d %b %Y").upper(),
            9, CYAN
        )

        text(95, 44, "PERSONAL AI", 9, CYAN)

        # Decorative HUD corners
        for x, dx in [(12, 1), (w-12, -1)]:
            for y, dy in [(8, 1), (h-8, -1)]:
                hud.create_line(
                    x, y,
                    x + dx*28, y,
                    fill=DIM, width=2
                )
                hud.create_line(
                    x, y,
                    x, y + dy*18,
                    fill=DIM, width=2
                )

        # Reactor glow
        for scale, ink, width in [
            (1.07, "#073044", 2),
            (1.02, "#0b4660", 1),
            (0.92, "#073b50", 3),
            (0.78, "#0b4660", 2),
            (0.62, "#15566d", 2),
            (0.54, "#0b3447", 7)
        ]:
            circle(radius * scale, ink, width)

        # Rotating segmented rings
        for scale, count, direction, width in [
            (1.04, 3, 1, 3),
            (0.94, 8, -1.4, 5),
            (0.82, 4, 1.8, 3),
            (0.70, 12, -2.1, 4),
            (0.58, 3, 2.5, 2)
        ]:

            r = radius * scale

            for i in range(count):
                start = (
                    t * speed * direction
                    + i * 360 / count
                ) % 360

                hud.create_arc(
                    cx-r, cy-r,
                    cx+r, cy+r,
                    start=start,
                    extent=235/count,
                    outline=color,
                    width=width,
                    style="arc"
                )

        # Precision markings
        for i in range(120):
            a = math.radians(i*3)

            r1 = radius * (
                0.845 if i % 5 == 0 else 0.87
            )
            r2 = radius * 0.90

            hud.create_line(
                cx + math.cos(a)*r1,
                cy + math.sin(a)*r1,
                cx + math.cos(a)*r2,
                cy + math.sin(a)*r2,
                fill=color if i % 5 == 0 else DIM,
                width=2 if i % 5 == 0 else 1
            )

        # Moving orbital lights
        for i in range(3):
            a = t * 0.8 + i * math.tau / 3
            x = cx + math.cos(a)*radius*1.07
            y = cy + math.sin(a)*radius*1.07

            hud.create_oval(
                x-4, y-4,
                x+4, y+4,
                fill=color,
                outline=WHITE
            )

        # Center
        pulse = 2 * math.sin(t*3)

        circle(radius*0.48 + pulse, color, 2)

        text(cx, cy-10, "JARVIS", 17, WHITE)
        text(cx, cy+15, status, 9, color)

        # System gauges
        def gauge(x, y, name, value):

            width = min(160, w*0.20)

            label = (
                f"{value:.0f}%"
                if value is not None
                else "N/A"
            )

            hud.create_text(
                x, y,
                text=name,
                anchor="w",
                fill=WHITE,
                font=("DejaVu Sans Mono", 10, "bold")
            )

            hud.create_text(
                x+width, y,
                text=label,
                anchor="e",
                fill=color,
                font=("DejaVu Sans Mono", 10, "bold")
            )

            for j in range(20):
                p = x + j * width / 20

                active = (
                    value is not None
                    and j * 5 < value
                )

                hud.create_rectangle(
                    p, y+14,
                    p+width/20-2, y+23,
                    fill=color if active else "#103044",
                    outline=""
                )

        gauge(32, cy-55, "CPU", stats[0])
        gauge(32, cy+25, "RAM", stats[1])

        right = w - min(160, w*0.20) - 32

        gauge(right, cy-55, "DISK", stats[2])
        gauge(right, cy+25, "BATTERY", stats[3])

        # Animated activity indicator
        for i in range(41):
            x = cx + (i-20)*5

            if status == "LISTENING":
                amplitude = 5 + abs(
                    math.sin(t*12+i*0.6)
                )*11

            elif status == "SPEAKING":
                amplitude = 3 + abs(
                    math.sin(t*9+i*0.5)
                )*10

            elif status == "THINKING":
                amplitude = 3 + abs(
                    math.sin(t*7+i*0.3)
                )*7

            else:
                amplitude = 2 + abs(
                    math.sin(t*2+i*0.2)
                )*2

            hud.create_line(
                x, h-20-amplitude,
                x, h-20+amplitude,
                fill=color,
                width=2
            )

        text(78, h-20, "LINUX MINT", 9, DIM)
        text(w-90, h-20, "F11 FULLSCREEN", 9, DIM)

        root.after(40, draw)

    draw()
