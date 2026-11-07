import tkinter as tk
from tkinter import ttk
import cv2
import face_recognition
import pickle
from PIL import Image, ImageTk
import os

class RegisterFaceFrame(tk.Frame):
    def __init__(self, parent, username, email, dob, on_complete):
        super().__init__(parent, bg="black")
        self.username = username
        self.email = email
        self.dob = dob
        self.on_complete = on_complete
        self.video_size = (300, 240)
        self.capture = cv2.VideoCapture(0)
        self.after_id = None
        self.typing_text = ""
        self.typed_index = 0

        self._build_ui()
        self.update_video()

    def _build_ui(self):
        self.card = tk.Frame(self, bg="#1e1e1e", bd=0)
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=600, height=300)

        self.video_label = tk.Label(self.card, bg="black")
        self.video_label.place(relx=0.25, rely=0.5, anchor="center")

        self.instruction = tk.Label(self.card, text="📸 Capture in a well-lit environment",
                                    fg="white", bg="#1e1e1e",
                                    font=("Segoe UI", 12, "italic"))
        self.instruction.place(relx=0.5, rely=0.05, anchor="center")

        self.capture_btn = ttk.Button(self.card, text="Capture Face", command=self.capture_face)
        self.capture_btn.place(relx=0.75, rely=0.88, anchor="center")

        self.status_label = tk.Label(self.card, text="", fg="white", bg="#1e1e1e", font=("Segoe UI", 10))
        self.status_label.place(relx=0.25, rely=0.92, anchor="center")

        self.summary_label = tk.Label(self.card, text="", fg="white", bg="#1e1e1e", justify="left",
                                       font=("Consolas", 11))
        self.summary_label.place(relx=0.58, rely=0.3, anchor="w")

    def update_video(self):
        ret, frame = self.capture.read()
        if ret:
            frame = cv2.resize(frame, self.video_size)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb_frame)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        self.after_id = self.after(15, self.update_video)

    def capture_face(self):
        ret, frame = self.capture.read()
        if not ret:
            self.status_label.config(text="❌ Failed to capture from camera")
            return

        encodings = face_recognition.face_encodings(frame)
        if encodings:
            face_encoding = encodings[0]

            # Save encoding to disk
            with open(f"pkls/{self.username}.pkl", "wb") as f:
                pickle.dump(face_encoding, f)

            self.status_label.config(text="✅ Face registered successfully")

            # Store frame in memory (no saving to file)
            self.captured_frame = frame.copy()

            self.after(1000, self._show_summary)
        else:
            self.status_label.config(text="⚠️ No face found. Try again.")


    def _show_summary(self):
        self.capture.release()
        if self.after_id:
            self.after_cancel(self.after_id)

        self.video_label.destroy()
        if hasattr(self, "captured_frame"):
            rgb_img = cv2.cvtColor(self.captured_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb_img).resize((280, 220))
            photo = ImageTk.PhotoImage(img)
            self.photo_label = tk.Label(self.card, image=photo, bg="black")
            self.photo_label.image = photo
            self.photo_label.place(relx=0.25, rely=0.5, anchor="center")
        self.typing_text = f"Name : {self.username}\nEmail: {self.email}\nDOB  : {self.dob}"
        self.typed_index = 0
        self.summary_label.config(text="")
        self._type_summary()


    def _type_summary(self):
        if self.typed_index <= len(self.typing_text):
            self.summary_label.config(text=self.typing_text[:self.typed_index])
            self.typed_index += 1
            self.after(40, self._type_summary)
        else:
            self.after(1000, self._finish)

    def _finish(self):
        self.on_complete()

    def cleanup(self):
        if hasattr(self, "capture") and self.capture.isOpened():
            self.capture.release()
        if self.after_id:
            self.after_cancel(self.after_id)
        try:
            cv2.destroyAllWindows()
        except:
            pass
