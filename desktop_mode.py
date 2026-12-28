import tkinter as tk

def install_desktop(root, hud, log, entry, button):

    transparent = [False]
    pinned = [False]
    mini = [False]
    previous = [None]

    bar = tk.Frame(root, bg="#020b14")
    bar.pack(before=hud, fill="x", padx=15, pady=5)

    def make_button(name, command):
        b = tk.Button(
            bar,
            text=name,
            command=command,
            bg="#092330",
            fg="#00eaff",
            activebackground="#00eaff",
            activeforeground="#020b14",
            font=("Ubuntu", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=5
        )
        b.pack(side="left", padx=4)
        return b

    def transparency(event=None):
        transparent[0] = not transparent[0]

        root.attributes(
            "-alpha",
            0.78 if transparent[0] else 1.0
        )

        glass.config(
            text="Glass ON" if transparent[0]
            else "Glass OFF"
        )

    def pin(event=None):
        pinned[0] = not pinned[0]

        root.attributes("-topmost", pinned[0])

        top.config(
            text="Pinned ON" if pinned[0]
            else "Pin window"
        )

    def compact(event=None):

        if not mini[0]:
            previous[0] = root.geometry()

            root.attributes("-fullscreen", False)
            root.minsize(420, 230)

            hud.pack_forget()
            log.pack_forget()

            root.geometry(
                f"460x260+{max(0, root.winfo_screenwidth()-480)}+65"
            )

            root.attributes("-topmost", True)

            small.config(text="Restore")
            mini[0] = True

        else:
            root.minsize(700, 550)

            widgets = [
                w for w in root.pack_slaves()
                if w is not bar
            ]

            if widgets:
                hud.pack(
                    before=widgets[0],
                    fill="x"
                )

                log.pack(
                    before=widgets[0],
                    fill="both",
                    expand=True,
                    padx=18,
                    pady=5
                )

            root.geometry(
                previous[0] or "1000x760"
            )

            root.attributes("-topmost", pinned[0])

            small.config(text="Mini mode")
            mini[0] = False

    glass = make_button("Glass OFF", transparency)
    top = make_button("Pin window", pin)
    small = make_button("Mini mode", compact)

    root.bind("<Control-g>", transparency)
    root.bind("<Control-p>", pin)
    root.bind("<Control-m>", compact)
