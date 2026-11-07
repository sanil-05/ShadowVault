import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

# === ShadowVault Stealth GUI ===
# Shows no OS title‑bar.  Custom window‑controls (minimise / close) fade‑in
# when the cursor is in the top‑right corner, then fade‑out when it leaves.
# ---------------------------------------------------------------------------

FADE_STEPS = 10          # number of fade‑in / fade‑out animation steps
FADE_INTERVAL = 20       # ms between opacity steps
HOTZONE_WIDTH = 120      # px from right edge that triggers control reveal
HOTZONE_HEIGHT = 40      # px from top edge that triggers control reveal

class ShadowVaultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        # basic window setup — frameless & dark style
        self.geometry("600x400+200+150")
        self.overrideredirect(True)          # hide OS chrome forever
        self.configure(bg="#121212")

        # Track fade state
        self.controls_visible = False
        self.current_alpha = 0.0             # 0 = fully transparent, 1 = opaque

        # Build UI
        self._build_control_panel()
        self._build_main_content()

        # Mouse‑motion listener for hot‑zone detection
        self.bind('<Motion>', self._on_mouse_move)

    # ---------------------------------------------------------------------
    #  Top‑right custom control panel  (fade‑in / fade‑out)
    # ---------------------------------------------------------------------
    def _build_control_panel(self):
        self.ctrl_frame = tk.Frame(self, bg="#121212")
        self.ctrl_frame.place(relx=1.0, y=0, anchor='ne')  # pin to top‑right
        self.ctrl_frame.attributes = {}  # store button refs to control hover

        # Close (✕)  -------------------------------------------------------
        btn_close = tk.Label(self.ctrl_frame, text=" ✕ ", fg="white", bg="#121212", font=("Segoe UI", 11))
        btn_close.pack(side=tk.RIGHT, padx=(0, 4))
        btn_close.bind('<Button-1>', lambda _e: self.destroy())
        btn_close.bind('<Enter>', lambda _e: btn_close.configure(bg="#ff4444"))
        btn_close.bind('<Leave>', lambda _e: btn_close.configure(bg="#121212"))

        # Minimise (▁)  ----------------------------------------------------
        btn_min = tk.Label(self.ctrl_frame, text=" ▁ ", fg="white", bg="#121212", font=("Segoe UI", 11))
        btn_min.pack(side=tk.RIGHT)
        btn_min.bind('<Button-1>', lambda _e: self.iconify())
        btn_min.bind('<Enter>', lambda _e: btn_min.configure(bg="#4444ff"))
        btn_min.bind('<Leave>', lambda _e: btn_min.configure(bg="#121212"))

        self.ctrl_frame.update_idletasks()
        self.ctrl_width = self.ctrl_frame.winfo_width()
        self.ctrl_frame.place_configure(x=self.winfo_width() - self.ctrl_width)
        self.ctrl_frame.attributes['alpha'] = 0.0
        self._set_controls_alpha(0.0)  # start invisible

    # ------------------------------------------------------------------
    def _set_controls_alpha(self, alpha: float):
        # Simulate opacity by adjusting bg color alpha via wm_attributes for mac/win   (fallback: just hide)
        # Tk doesn’t support per‑widget alpha; easiest portable trick: show/hide via place_forget/ place.
        if alpha <= 0.01:
            self.ctrl_frame.place_forget()
        else:
            if not self.controls_visible:
                # show if previously hidden
                self.ctrl_frame.place(x=self.winfo_width() - self.ctrl_width, y=0)
            # Could integrate platform‑specific wm_attributes here if needed.
        self.current_alpha = alpha

    # ------------------------------------------------------------------
    def _fade_in(self, step=0):
        if step > FADE_STEPS:
            self.controls_visible = True
            return
        alpha = step / FADE_STEPS
        self._set_controls_alpha(alpha)
        self.after(FADE_INTERVAL, self._fade_in, step + 1)

    def _fade_out(self, step=0):
        if step > FADE_STEPS:
            self.controls_visible = False
            self._set_controls_alpha(0.0)
            return
        alpha = 1 - (step / FADE_STEPS)
        self._set_controls_alpha(alpha)
        self.after(FADE_INTERVAL, self._fade_out, step + 1)

    # ------------------------------------------------------------------
    def _on_mouse_move(self, event):
        x_from_right = self.winfo_width() - event.x
        y = event.y
        in_hotzone = (x_from_right <= HOTZONE_WIDTH and y <= HOTZONE_HEIGHT)
        if in_hotzone and not self.controls_visible:
            self._fade_in()
        elif not in_hotzone and self.controls_visible:
            self._fade_out()

    # ------------------------------------------------------------------
    # Main ShadowVault landing content (logo + button)
    # ------------------------------------------------------------------
    def _build_main_content(self):
        logo_frame = tk.Frame(self, bg="#121212")
        logo_frame.pack(pady=60)

        if os.path.exists("shadowvault_logo.png"):
            img = Image.open("shadowvault_logo.png").resize((120, 120))
            logo = ImageTk.PhotoImage(img)
            tk.Label(logo_frame, image=logo, bg="#121212").pack()
            self.logo_ref = logo  # keep reference
        else:
            tk.Label(logo_frame, text="ShadowVault", fg="white", bg="#121212", font=("Segoe UI", 20, "bold")) .pack()

        ttk.Style().configure('SV.TButton', font=("Segoe UI", 12), padding=6)
        ttk.Button(self, text="Start ShadowVault", style='SV.TButton', command=self._start_shadowvault).pack(pady=20)

    # ------------------------------------------------------------------
    def _start_shadowvault(self):
        print("[ShadowVault] -> Next step: face authentication screen ...")
        # Placeholder; you’ll swap in your face‑auth window next.

# ----------------------------------------------------------------------
if __name__ == '__main__':
    app = ShadowVaultApp()
    app.mainloop()
