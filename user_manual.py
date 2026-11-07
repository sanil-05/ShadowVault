# -------------------------------------------------------------
# user_manual.py
# Dummy auto‑playing slide carousel with dot indicators
# and a “Register Face” button that triggers a callback.
# -------------------------------------------------------------
import tkinter as tk

SLIDE_INTERVAL = 3000   # ms between auto‑switches
DOT_SIZE       = 10     # px diameter of the dots
DOT_GAP        = 8      # space between dots


class UserManualFrame(tk.Frame):
    """
    Usage:
        import user_manual
        um = user_manual.UserManualFrame(parent, on_register=my_callback)
        um.pack(fill='both', expand=True)
    """
    def __init__(self, parent, slides=None, on_register=None, **kwargs):
        super().__init__(parent, bg="white", **kwargs)
        self.on_register = on_register

        # Dummy slide data if none supplied
        self.slides = slides or [
            {"text": "Your files stay safe 🔒", "color": "#222244"},
            {"text": "Welcome to ShadowVault", "color": "#1e1e1e"},
            {"text": "Facial unlock in seconds", "color": "#441e1e"},
            {"text": "Multi user access system", "color": "#341e1e"},
            {"text": "Your trusted partner", "color": "brown"},
        ]

        self.current = 0
        self._build_ui()
        self._show_slide(0)
        self._auto_loop()

    # -------------- UI --------------------------------------------------
    def _build_ui(self):
        # main slide area
        self.slide_area = tk.Frame(self, bg="white")
        self.slide_area.pack(fill="both", expand=True)

        # dots container
        self.dots = []
        dots_frame = tk.Frame(self, bg="white")
        dots_frame.pack(pady=12)
        for _ in self.slides:
            dot = tk.Canvas(dots_frame,
                            width=DOT_SIZE, height=DOT_SIZE,
                            highlightthickness=0, bg="white")
            dot.create_oval(0, 0, DOT_SIZE, DOT_SIZE, fill="#444444", outline="")
            dot.pack(side="left", padx=(0, DOT_GAP))
            self.dots.append(dot)

        # Register button (bottom‑right)
        btn_frame = tk.Frame(self, bg="white")
        btn_frame.pack(fill="x", pady=(0, 20))
        btn_frame.columnconfigure(0, weight=1)   # push button to the right
        tk.Button(
            btn_frame, text="Register Face >>",
            font=("Segoe UI", 12, "bold"),
            fg="white", bg="#00eaff", activebackground="#6666cc",#00eaff
            command=self._handle_register
        ).grid(row=0, column=1, sticky="e", padx=20)

    # -------------- Slide Handling --------------------------------------
    def _show_slide(self, index):
        # clear old content
        for w in self.slide_area.winfo_children():
            w.destroy()

        slide = self.slides[index]
        bg = slide.get("color", "#222")
        txt = slide.get("text", "")

        # slide content
        frame = tk.Frame(self.slide_area, bg=bg)
        frame.pack(fill="both", expand=True)
        tk.Label(
            frame, text=txt,
            font=("Segoe UI", 20, "bold"),
            fg="white", bg=bg
        ).pack(expand=True)

        # dots update
        for i, dot in enumerate(self.dots):
            color = "#dddddd" if i == index else "#444444"
            dot.itemconfig(1, fill=color)

        self.current = index

    def _next_slide(self):
        nxt = (self.current + 1) % len(self.slides)
        self._show_slide(nxt)

    def _auto_loop(self):
        self._next_slide()
        self.after(SLIDE_INTERVAL, self._auto_loop)

    # -------------- Register Button -------------------------------------
    def _handle_register(self):
        if callable(self.on_register):
            self.on_register()

