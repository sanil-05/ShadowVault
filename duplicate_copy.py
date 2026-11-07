import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

# ShadowVault Stealth GUI — v2
# ▸ Frameless window (overrideredirect)
# ▸ Custom minimise ▁, maximise/restore ▢, close ✕ controls fade‑in on hover
# ▸ No layout shift / white border

FADE_STEPS = 10          # steps in fade animation
FADE_INTERVAL = 20       # ms between opacity steps
HOTZONE_WIDTH = 120      # px from right edge
HOTZONE_HEIGHT = 40      # px from top edge

class ShadowVaultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("600x400+200+150")
        self.overrideredirect(True)          # frameless forever
        self.configure(bg="#121212")

        self.controls_visible = False
        self.ctrl_frame = None
        self.is_maximised = False

        self.bind('<Motion>', self._mouse_motion)
        self.bind("<Unmap>", self._on_unmap)
        self.bind("<Map>", self._on_map)

        self._build_controls()
        self._build_content()

    # ------------------------------------------------------------
    def _build_controls(self):
        self.ctrl_frame = tk.Frame(self, bg="#121212")
        self.ctrl_frame.place(relx=1.0, y=0, anchor='ne')

        # ✕ close ------------------------------------------------
        btn_close = tk.Label(self.ctrl_frame, text=" ✕ ", fg="white", bg="#121212", font=("Segoe UI", 11))
        btn_close.pack(side=tk.RIGHT, padx=(0, 4))
        btn_close.bind('<Enter>', lambda e: btn_close.config(bg="#ff4444"))
        btn_close.bind('<Leave>', lambda e: btn_close.config(bg="#121212"))
        btn_close.bind('<Button-1>', lambda e: self.destroy())

        # ▢ maximise / restore ----------------------------------
        btn_max = tk.Label(self.ctrl_frame, text=" ◻ ", fg="white", bg="#121212", font=("Segoe UI", 11))
        btn_max.pack(side=tk.RIGHT)
        btn_max.bind('<Enter>', lambda e: btn_max.config(bg="#4444ff"))
        btn_max.bind('<Leave>', lambda e: btn_max.config(bg="#121212"))
        btn_max.bind('<Button-1>', self._toggle_maximise)

        # ▁ minimise --------------------------------------------
        btn_min = tk.Label(self.ctrl_frame, text=" ⎯ ", fg="white", bg="#121212", font=("Segoe UI", 11))
        btn_min.pack(side=tk.RIGHT)
        btn_min.bind('<Enter>', lambda e: btn_min.config(bg="#4444ff"))
        btn_min.bind('<Leave>', lambda e: btn_min.config(bg="#121212"))
        btn_min.bind('<Button-1>', self._minimise)

        # initial hide
        self.ctrl_frame.update_idletasks()
        self.ctrl_width = self.ctrl_frame.winfo_width()
        self._set_ctrl_alpha(0)

    # ------------------------------------------------------------
    def _set_ctrl_alpha(self, alpha):
        # Since Tk lacks per‑widget alpha, we mimic by show/ hide
        if alpha <= 0:
            self.ctrl_frame.place_forget()
        else:
            self.ctrl_frame.place(x=self.winfo_width()-self.ctrl_width, y=0)
        self.current_alpha = alpha

    def _fade_in(self, step=0):
        if step>FADE_STEPS:
            self.controls_visible = True; return
        self._set_ctrl_alpha(1)
        self.after(FADE_INTERVAL, self._fade_in, step+1)

    def _fade_out(self, step=0):
        if step>FADE_STEPS:
            self.controls_visible = False; self._set_ctrl_alpha(0); return
        self.after(FADE_INTERVAL, self._fade_out, step+1)

    #def _mouse_motion(self, event):
        #in_zone = (self.winfo_width()-event.x<=HOTZONE_WIDTH and event.y<=HOTZONE_HEIGHT)
        #if in_zone and not self.controls_visible:
            #self._fade_in()
        #if not in_zone and self.controls_visible:
            #self._fade_out()

    def _mouse_motion(self, event):
    # Check if cursor is in top-right hotzone
        x_from_right = self.winfo_width() - event.x
        y = event.y
        in_hotzone = (x_from_right <= HOTZONE_WIDTH and y <= HOTZONE_HEIGHT)

        # Check if mouse is over control frame or its children
        widget_under_mouse = self.winfo_containing(event.x_root, event.y_root)
        in_ctrl_panel = widget_under_mouse and (
            widget_under_mouse == self.ctrl_frame or self._is_child_of(widget_under_mouse, self.ctrl_frame)
        )

        if (in_hotzone or in_ctrl_panel) and not self.controls_visible:
            self._fade_in()
        elif not (in_hotzone or in_ctrl_panel) and self.controls_visible:
            self._fade_out()

  

    # maximise / restore
    def _toggle_maximise(self, _e):
        if self.is_maximised:
            # --- restore ---
            self.attributes("-fullscreen", False)
            self.overrideredirect(True)          # back to frameless
            self.geometry("600x400+200+150")
            self.is_maximised = False
        else:
            # --- maximise (fullscreen) ---
            self.overrideredirect(False)         # must disable for fullscreen
            self.attributes("-fullscreen", True)
            self.is_maximised = True


    def _minimise(self, _e=None):
        self.withdraw()
        self.overrideredirect(False)   # temporarily give control back to WM
        self.iconify()

    def _on_unmap(self, event):
    # when minimized, do nothing (window already hidden)
        pass

    def _on_map(self, event):
    # when restored from minimize, return to stealth
        self.after(10, lambda: self.overrideredirect(True))

    def _is_child_of(self, widget, parent):
        while widget:
            if widget == parent:
                return True
            widget = widget.master
        return False


    # ------------------------------------------------------------
    def _build_content(self):
        logo_frame = tk.Frame(self, bg="#121212")
        logo_frame.pack(pady=60)
        if os.path.exists("SHADOWVAULT.png"):
            image = Image.open("SHADOWVAULT.png").resize((300,300))
            logo_img = ImageTk.PhotoImage(image)
            tk.Label(logo_frame, image=logo_img, bg="#121212").pack()
            self.logo_ref = logo_img
        else:
            tk.Label(logo_frame, text="ShadowVault", fg="white", bg="#121212", font=("Segoe UI", 20, 'bold')).pack()

        ttk.Style().configure('SV.TButton', font=("Segoe UI", 12), padding=6)
        ttk.Button(self, text="Start ShadowVault", style='SV.TButton', command=self._start).pack(pady=20)

    def _start(self):
        print("[ShadowVault] Face authentication coming next...")

if __name__ == '__main__':
    ShadowVaultApp().mainloop()
ss
