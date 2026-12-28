from reactor_3d import Reactor3D
import tkinter as tk
import math
import time
import random
import shutil
from pathlib import Path

BG = "#01070d"
CYAN = "#00eaff"
BLUE = "#008bff"
WHITE = "#ddfaff"
DIM = "#134760"
GREEN = "#00ffae"
GOLD = "#ffac35"
PURPLE = "#b785ff"

def install_cinematic(root, hud, log, entry, state, button):

    root.title("J.A.R.V.I.S | Intelligence System")
    root.configure(bg=BG)

    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()

    root.geometry(
        f"{min(1350,sw-60)}x{min(900,sh-100)}+30+30"
    )

    root.minsize(720, 570)

    options = {
        "glass": False,
        "full": False,
        "chat": False,
        "pin": False,
        "mini": False,
        "old_geometry": None,
        "borderless": False
    }

    stats = [0, 0, 0, None]
    previous = [None]

    started = time.monotonic()
    reactor = Reactor3D()

    particles = [
        (
            random.random(),
            random.random(),
            random.uniform(0.005, 0.025),
            random.uniform(0, math.tau)
        )
        for _ in range(55)
    ]

    checks = [
        w for w in root.winfo_children()
        if isinstance(w, tk.Checkbutton)
    ]

    for widget in root.pack_slaves():
        widget.pack_forget()

    toolbar = tk.Frame(root, bg="#03111c")
    toolbar.pack(fill="x")

    title = tk.Label(
        toolbar,
        text="  J . A . R . V . I . S    /    V4",
        bg="#03111c",
        fg=CYAN,
        font=("DejaVu Sans Mono", 11, "bold")
    )

    title.pack(side="left", padx=8, pady=8)

    bottom = tk.Frame(root, bg=BG)
    bottom.pack(side="bottom", fill="x")

    controls = tk.Frame(bottom, bg=BG)
    controls.pack(fill="x", padx=12)

    for check in checks:

        check.configure(
            bg=BG,
            fg="#77d9ec",
            activebackground=BG,
            activeforeground=WHITE,
            selectcolor="#0a2233",
            font=("Ubuntu", 10),
            highlightthickness=0
        )

        check.pack(
            in_=controls,
            side="left",
            padx=8,
            pady=5
        )

    input_row = tk.Frame(bottom, bg="#071725")
    input_row.pack(fill="x", padx=18, pady=12)

    entry.configure(
        bg="#071725",
        fg=WHITE,
        insertbackground=CYAN,
        font=("Ubuntu", 14),
        relief="flat",
        highlightthickness=0
    )

    entry.pack(
        in_=input_row,
        side="left",
        fill="x",
        expand=True,
        padx=15,
        ipady=11
    )

    button.configure(
        bg=CYAN,
        fg=BG,
        activebackground=WHITE,
        relief="flat",
        font=("Ubuntu", 11, "bold"),
        padx=24,
        pady=8,
        cursor="hand2"
    )

    button.pack(
        in_=input_row,
        side="right",
        padx=5,
        pady=5
    )

    send_button = tk.Button(
        input_row,
        text="SEND",
        command=lambda: entry.event_generate("<Return>"),
        bg="#113b50",
        fg=CYAN,
        activebackground=CYAN,
        relief="flat",
        font=("Ubuntu", 10, "bold"),
        padx=18,
        pady=8,
        cursor="hand2"
    )

    send_button.pack(side="right", padx=4)

    log.configure(
        bg="#061522",
        fg="#bcefff",
        font=("Ubuntu", 12),
        height=7,
        relief="flat",
        padx=16,
        pady=10,
        highlightthickness=1,
        highlightbackground=DIM
    )

    latest = tk.Label(
        root,
        text="SYSTEM ONLINE",
        bg=BG,
        fg=WHITE,
        font=("Ubuntu", 12),
        wraplength=900,
        justify="center"
    )

    latest.pack(side="bottom", fill="x", pady=5)

    hud.configure(
        bg=BG,
        highlightthickness=0,
        width=1,
        height=1
    )

    hud.pack(fill="both", expand=True)

    def add_button(name, command):

        b = tk.Button(
            toolbar,
            text=name,
            command=command,
            bg="#061a29",
            fg=CYAN,
            activebackground="#12465c",
            activeforeground=WHITE,
            relief="flat",
            font=("Ubuntu", 9, "bold"),
            padx=10,
            pady=6,
            cursor="hand2",
            highlightthickness=0
        )

        b.pack(side="right", padx=3, pady=5)
        return b

    def glass(event=None):

        options["glass"] = not options["glass"]

        root.attributes(
            "-alpha",
            0.80 if options["glass"] else 1.0
        )

        glass_button.config(
            text="GLASS ON" if options["glass"]
            else "GLASS"
        )

    def pin(event=None):

        options["pin"] = not options["pin"]

        root.attributes(
            "-topmost",
            options["pin"] or options["mini"]
        )

        pin_button.config(
            text="PINNED" if options["pin"]
            else "PIN"
        )

    def chat(event=None):

        if options["mini"]:
            return

        options["chat"] = not options["chat"]

        if options["chat"]:

            log.pack(
                side="bottom",
                fill="x",
                padx=18,
                pady=5,
                before=hud
            )

            log.see("end")
            chat_button.config(text="HIDE CHAT")

        else:

            log.pack_forget()
            chat_button.config(text="CHAT")

    def fullscreen(event=None):

        if options["mini"]:
            mini()

        options["full"] = not options["full"]

        root.attributes(
            "-fullscreen",
            options["full"]
        )

    def exit_full(event=None):

        options["full"] = False
        root.attributes("-fullscreen", False)

        if options["borderless"]:
            options["borderless"] = False
            root.overrideredirect(False)

    def borderless(event=None):

        options["borderless"] = not options["borderless"]

        root.overrideredirect(
            options["borderless"]
        )

    def mini(event=None):

        if not options["mini"]:

            exit_full()

            options["old_geometry"] = root.geometry()
            options["mini"] = True

            root.minsize(300, 300)

            bottom.pack_forget()
            latest.pack_forget()
            log.pack_forget()
            toolbar.pack_forget()

            root.geometry(
                f"330x330+{max(0,sw-360)}+70"
            )

            root.attributes("-topmost", True)

        else:

            options["mini"] = False

            root.minsize(720, 570)

            toolbar.pack(
                side="top",
                fill="x",
                before=hud
            )

            bottom.pack(
                side="bottom",
                fill="x",
                before=hud
            )

            latest.pack(
                side="bottom",
                fill="x",
                pady=5,
                before=hud
            )

            if options["chat"]:
                log.pack(
                    side="bottom",
                    fill="x",
                    padx=18,
                    pady=5,
                    before=hud
                )

            root.geometry(options["old_geometry"])

            root.attributes(
                "-topmost",
                options["pin"]
            )

    add_button("FULL", fullscreen)
    add_button("MINI", mini)

    glass_button = add_button("GLASS", glass)
    pin_button = add_button("PIN", pin)
    chat_button = add_button("CHAT", chat)

    root.bind("<F11>", fullscreen)
    root.bind("<Escape>", exit_full, add="+")
    root.bind("<Control-g>", glass)
    root.bind("<Control-m>", mini)
    root.bind("<Control-p>", pin)
    root.bind("<Control-h>", chat)
    root.bind("<Control-b>", borderless)

    hud.bind("<Double-Button-1>", mini)

    drag = [0, 0]

    def begin_drag(event):

        drag[0] = event.x_root - root.winfo_x()
        drag[1] = event.y_root - root.winfo_y()

    def move(event):

        if options["mini"] or options["borderless"]:

            x = event.x_root - drag[0]
            y = event.y_root - drag[1]

            root.geometry(f"+{max(0,x)}+{max(0,y)}")

    hud.bind("<ButtonPress-1>", begin_drag)
    hud.bind("<B1-Motion>", move)

    def telemetry():

        try:

            cpu = list(map(
                int,
                Path("/proc/stat").read_text()
                .splitlines()[0].split()[1:9]
            ))

            total = sum(cpu)
            idle = cpu[3] + cpu[4]

            if previous[0]:

                dt = total - previous[0][0]
                di = idle - previous[0][1]

                if dt > 0:
                    stats[0] = max(
                        0, min(100, 100*(1-di/dt))
                    )

            previous[0] = total, idle

            memory = {}

            for line in Path("/proc/meminfo").read_text().splitlines():

                parts = line.split()

                memory[parts[0].strip(":")] = int(parts[1])

            stats[1] = 100 * (
                1-memory["MemAvailable"]/memory["MemTotal"]
            )

            disk = shutil.disk_usage(Path.home())

            stats[2] = 100*disk.used/disk.total

            for path in Path(
                "/sys/class/power_supply"
            ).glob("BAT*/capacity"):

                stats[3] = int(path.read_text().strip())
                break

        except Exception:
            pass

        root.after(1500, telemetry)

    telemetry()

    def update_message():

        try:

            lines = [
                line.strip()
                for line in log.get(
                    "end-15l", "end"
                ).splitlines()
                if line.strip()
            ]

            if lines:

                message = lines[-1]

                if len(message) > 150:
                    message = message[:147] + "..."

                latest.configure(
                    text=message,
                    wraplength=max(
                        300, root.winfo_width()-80
                    )
                )

        except Exception:
            pass

        root.after(250, update_message)

    update_message()

    def animate():

        t = time.monotonic() - started

        w = hud.winfo_width()
        h = hud.winfo_height()

        if w < 100 or h < 100:
            root.after(80, animate)
            return

        hud.delete("all")

        small = options["mini"]

        cx = w/2
        cy = h/2

        r = min(
            w*(0.41 if small else 0.225),
            h*(0.40 if small else 0.375)
        )

        r *= min(1, 0.35+t*0.65)

        if state.get("rec"):

            color = GREEN
            mode = "LISTENING"
            speed = 50

        elif state.get("busy"):

            color = GOLD
            mode = "PROCESSING"
            speed = 85

        elif (
            state.get("speaker")
            and state["speaker"].poll() is None
        ):

            color = PURPLE
            mode = "SPEAKING"
            speed = 40

        else:

            color = CYAN
            mode = "ONLINE"
            speed = 14

        def text(x, y, value, size=10, ink=CYAN):

            hud.create_text(
                x, y,
                text=value,
                fill=ink,
                font=("DejaVu Sans Mono", size, "bold")
            )

        def ring(rad, ink, width=1):

            hud.create_oval(
                cx-rad, cy-rad,
                cx+rad, cy+rad,
                outline=ink,
                width=width
            )

        def arc(rad, start_angle, extent, ink, width):

            hud.create_arc(
                cx-rad, cy-rad,
                cx+rad, cy+rad,
                start=start_angle % 360,
                extent=extent,
                style="arc",
                outline=ink,
                width=width
            )

        def point(rad, degree):

            a = math.radians(degree)

            return (
                cx + math.cos(a)*rad,
                cy + math.sin(a)*rad
            )

        # Atmospheric background

        if not small:

            for x in range(0, w, 65):

                hud.create_line(
                    x, 0, x, h,
                    fill="#04131e"
                )

            for y in range(0, h, 65):

                hud.create_line(
                    0, y, w, y,
                    fill="#04131e"
                )

            for px, py, velocity, phase in particles:

                x = ((px+t*velocity) % 1)*w
                y = py*h + math.sin(t+phase)*9

                size = 1.4 + math.sin(t*2+phase)

                hud.create_oval(
                    x-size, y-size,
                    x+size, y+size,
                    fill="#137494",
                    outline=""
                )


        reactor.draw(
            hud,
            cx,
            cy,
            r * 0.90,
            t,
            color,
            mode,
            state,
            small
        )

        if not small:

            # HUD connection lines

            for direction in (-1, 1):

                for vertical in (-1, 1):

                    x1 = cx + direction*r*1.03
                    y1 = cy + vertical*r*0.38

                    x2 = cx + direction*r*1.28
                    y2 = cy + vertical*r*0.62

                    x3 = cx + direction*w*0.315

                    hud.create_line(
                        x1,y1,x2,y2,x3,y2,
                        fill="#17637e",
                        width=1
                    )

                    hud.create_oval(
                        x1-3,y1-3,
                        x1+3,y1+3,
                        fill=color,
                        outline=""
                    )

            def gauge(x, y, label, value):

                radius = min(w*0.052, h*0.11)

                hud.create_oval(
                    x-radius-6, y-radius-6,
                    x+radius+6, y+radius+6,
                    outline="#0b425a",
                    width=1
                )

                hud.create_arc(
                    x-radius,y-radius,
                    x+radius,y+radius,
                    start=-45,
                    extent=270,
                    style="arc",
                    outline="#0a3144",
                    width=5
                )

                if value is not None:

                    hud.create_arc(
                        x-radius,y-radius,
                        x+radius,y+radius,
                        start=225,
                        extent=-270*value/100,
                        style="arc",
                        outline=color,
                        width=5
                    )

                text(
                    x, y-4,
                    f"{value:.0f}%" if value is not None
                    else "N/A",
                    max(10,int(radius*0.27)),
                    WHITE
                )

                text(
                    x, y+radius*0.49,
                    label,
                    9,
                    color
                )

            gauge(w*0.12, h*0.32, "CPU", stats[0])
            gauge(w*0.12, h*0.69, "RAM", stats[1])
            gauge(w*0.88, h*0.32, "DISK", stats[2])
            gauge(w*0.88, h*0.69, "BATTERY", stats[3])

            text(
                w*0.12, 26,
                "SYSTEM STATUS",
                10, CYAN
            )

            text(
                w*0.88, 24,
                time.strftime("%H:%M:%S"),
                15, WHITE
            )

            text(
                w*0.88, 46,
                time.strftime("%d %b %Y").upper(),
                9, CYAN
            )

            text(
                w*0.12, 47,
                "LINUX MINT",
                9, "#559aae"
            )


            reactor.draw_wave(
                hud,
                cx,
                h - 27,
                color,
                mode
            )

            text(
                w*0.11, h-24,
                "JARVIS / V4",
                9,
                DIM
            )

            text(
                w*0.89, h-24,
                "GEMINI AI",
                9,
                DIM
            )

        root.after(50 if not small else 65, animate)

    animate()


    def restore_controls():
        for widget in checks:
            widget.lift()

        entry.lift()
        button.lift()
        send_button.lift()

    root.after(300, restore_controls)

    entry.focus_set()

