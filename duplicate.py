import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageEnhance
import random
import os
import shadowvault_db as db
from shadowvault_db import user_count
from user_manual import UserManualFrame
from user_info_form import UserInfoForm
from register_face_frame import RegisterFaceFrame
from dashboard import Dashboard
import subprocess
from access_folder import access_faces



FADE_STEPS = 10          # steps in fade animation
FADE_INTERVAL = 20       # ms between opacity steps
HOTZONE_WIDTH = 120      # px from right edge
HOTZONE_HEIGHT = 40      # px from top edge

# -------- config --------
LOGO_PATH = "images/fire.png"   # transparent PNG (768×768 or similar)
WIDTH, HEIGHT = 768, 768     # canvas size
GLITCH_FRAMES = 8            # how many frames per burst
SLICE_HEIGHT = 40            # px height of one horizontal slice
FRAME_DELAY = 15             # ms between frames  (≈ 60‑70 fps)
# ------------------------


class ShadowVaultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        #self.geometry("600x400+200+150")
        self.overrideredirect(True)          # frameless forever
        self.configure(bg="#121212")

        self.controls_visible = False
        self.ctrl_frame = None
        self.is_maximised = True
        #self.glitch_active = True----------#

        self.bind('<Motion>', self._mouse_motion)
        self.bind("<Unmap>", self._on_unmap)
        self.bind("<Map>", self._on_map)

        self._build_controls()
        self.protocol("WM_DELETE_WINDOW", self._safe_exit)

        #self._build_content()
        

        self.title("ShadowVault")
        self.canvas = tk.Canvas(self, width=WIDTH, height=HEIGHT, bg="black", highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.ctrl_frame.lift()


        # load image once
        self.img_orig = Image.open(LOGO_PATH).convert("RGBA").resize((600, 600), Image.Resampling.LANCZOS)

        self.tk_img_clean = ImageTk.PhotoImage(self.img_orig)
        self.canvas_img = self.canvas.create_image(WIDTH, HEIGHT//2, image=self.tk_img_clean)

        # bind key or button to trigger glitch
        self.bind("<space>", lambda e: self.start_glitch())
        self.canvas.bind("<Button-1>", lambda e: self.start_glitch())

        # storage for per‑frame PhotoImages (to keep ref)
        self.frame_imgs = []
        self.after(3000, self.auto_glitch_loop)  # start glitches 2 seconds after launch
        self._toggle_maximise(None)
        self.state('zoomed')  # Windows-style maximise (restores if user resizes later)
        # Schedule frame switch after 10 seconds (10000 ms)
        self.after(5000, self.show_user_manual)
        
        
    
    def start_glitch(self):
        self.frame_idx = 0
        self.do_glitch_frame()


    def do_glitch_frame(self):
        if self.frame_idx >= GLITCH_FRAMES:
            # reset to clean logo
            self.canvas.itemconfig(self.canvas_img, image=self.tk_img_clean)
            self.frame_imgs.clear()
            return

        # build one glitchy frame
        glitched = Image.new("RGBA", self.img_orig.size)
        y = 0
        while y < self.img_orig.height:
            slice_h = random.randint(SLICE_HEIGHT//2, SLICE_HEIGHT)
            box = (0, y, self.img_orig.width, min(y+slice_h, self.img_orig.height))
            segment = self.img_orig.crop(box)

            # random horizontal shift (left or right)
            dx = random.randint(-10, 10)
            # optional: tint every other slice for RGB split
            if random.random() < 0.3:
                tint = ImageEnhance.Color(segment).enhance(2.5)
                segment = Image.blend(segment, tint, 0.5)

            glitched.paste(segment, (dx, y))
            y += slice_h

        tk_frame = ImageTk.PhotoImage(glitched)
        self.frame_imgs.append(tk_frame)  # keep reference
        self.canvas.itemconfig(self.canvas_img, image=tk_frame)

        self.frame_idx += 1
        self.after(FRAME_DELAY, self.do_glitch_frame)

    def auto_glitch_loop(self):
        if not getattr(self, "glitch_active", True):
            return
        self.start_glitch()
        self.after(1000, self.auto_glitch_loop)

    def show_info_form(self):
        # hide manual
        self.manual_frame.pack_forget()

        # show info form
        
        self.info_form = UserInfoForm(self, on_proceed=self._show_face_registration)
        self.info_form.pack(fill="both", expand=True)
        self.ctrl_frame.lift()


    def _show_face_registration(self, name, email, dob):
        db.add_user(name, email, dob)
        self.info_form.pack_forget()

        self.face_frame = RegisterFaceFrame(self, username=name, email=email, dob=dob, on_complete=self._on_face_done)
        self.face_frame.pack(fill="both", expand=True)
        self.ctrl_frame.lift()


    def _on_face_done(self):
        self.face_frame.pack_forget()
        self.show_dashboard(self.face_frame.username)


    def show_dashboard(self, username):
        self.dashboard = Dashboard(self, username)
        self.dashboard.pack(fill="both", expand=True)
        self.ctrl_frame.lift()  # Keep control frame above


        

    def show_next_frame(self):
        #db.add_user(name, email, dob)
        # Remove the glitch canvas
        self.canvas.place_forget()
        

        # Create a new black frame
        self.next_frame = tk.Frame(self, bg="black")
        #self.next_frame.place(relx=0, rely=0, relwidth=1, relheight=1)# Save directly to database

        # Add welcome text
        label = tk.Label(self.next_frame, text="Detecting my VaultMaster...", fg="white", bg="black",
                         font=("Segoe UI", 28, "bold"))
        self.after(2000,lambda:access_faces(self))

        label.pack(expand=True)
        self.next_frame.pack(fill="both",expand=True)
        self.after(9000,lambda:self.show_dummy_frame())
        self.ctrl_frame.lift()

    def show_dummy_frame(self):
        self.next_frame.pack_forget()
        
        # Create a new black frame
        self.dummy_frame = tk.Frame(self, bg="black")
        #self.next_frame.place(relx=0, rely=0, relwidth=1, relheight=1)# Save directly to database

        # Add welcome text
        label = tk.Label(self.dummy_frame, text="This is the next frame!", fg="white", bg="black",
                         font=("Segoe UI", 28, "bold"))
        

        label.pack(expand=True)
        self.dummy_frame.pack(fill="both", expand=True)
        self.ctrl_frame.lift()


        

    def show_user_manual(self):
        # hide the logo canvas (don’t destroy)
        self.canvas.place_forget()
        if user_count()==0:
        # create the manual directly on root window
            self.manual_frame = UserManualFrame(self, on_register=self.show_info_form)
            self.manual_frame.pack(fill="both", expand=True)

            # keep control buttons on top
            self.ctrl_frame.lift()
        else:
            self.show_next_frame()
            

    # ------------------------------------------------------------
    def _build_controls(self):
        self.ctrl_frame = tk.Frame(self, bg="#121212")
        self.ctrl_frame.place(relx=1.0, y=0, anchor='ne')

        # ✕ close ------------------------------------------------
        btn_close = tk.Label(self.ctrl_frame, text=" ✕ ", fg="white", bg="#121212", font=("Segoe UI", 11))
        btn_close.pack(side=tk.RIGHT, padx=(0, 4))
        btn_close.bind('<Enter>', lambda e: btn_close.config(bg="#ff4444"))
        btn_close.bind('<Leave>', lambda e: btn_close.config(bg="#121212"))
        #btn_close.bind('<Button-1>', _safe_exit)
        btn_close.bind('<Button-1>', lambda e: self._safe_exit())

        #btn_close.bind('<Button-1>', self._safe_exit)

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

    def _safe_exit(self):
        try:
            if hasattr(self, "face_frame") and hasattr(self.face_frame, "cleanup"):
                self.face_frame.cleanup()
        except Exception as ex:
            print("Cleanup error:", ex)
        finally:
            if self.winfo_exists():  # <- this prevents double destroy
                self.destroy()



    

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


    

    def _start(self):
        print("[ShadowVault] Face authentication coming next...")

if __name__ == '__main__':
    db.init_db()
    ShadowVaultApp().mainloop()
