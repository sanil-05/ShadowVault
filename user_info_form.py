# user_info_form.py
import tkinter as tk
from datetime import datetime

class UserInfoForm(tk.Frame):
    """
    Collects user details, then calls `on_proceed(name, email, dob)`
    """
    def __init__(self, parent, on_proceed, **kwargs):
        super().__init__(parent, bg="black", **kwargs)
        self.on_proceed = on_proceed
        self._build_ui()

    # ---------- UI ----------
    def _build_ui(self):
        # centred card‑like container
        card = tk.Frame(self, bg="#202020", bd=0, highlightthickness=0)
        card.place(relx=0.5, rely=0.5, anchor="c")

        # rounded‑look by padding & border radius illusion
        card.config(padx=40, pady=30)

        title = tk.Label(card, text="Enter Your Details",
                         font=("Segoe UI", 18, "bold"),
                         fg="white", bg="#202020")
        title.pack(pady=(0, 20))

        # --- input fields ---
        self.name_var  = tk.StringVar()
        self.email_var = tk.StringVar()
        self.dob_var   = tk.StringVar()

        for label, var in (("Name", self.name_var),
                           ("E‑mail", self.email_var),
                           ("DOB (DD-MM-YYYY)", self.dob_var)):
            row = tk.Frame(card, bg="#202020")
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, width=18, anchor="w",
                     fg="#bbbbbb", bg="#202020", font=("Segoe UI", 10)).pack(side="left")
            tk.Entry(row, textvariable=var, width=30,
                     fg="white", bg="#303030", insertbackground="white",
                     relief="flat").pack(side="left")

        # --- proceed button ---
        tk.Button(card, text="Proceed ➜", font=("Segoe UI", 11, "bold"),
                  fg="white", bg="#4444aa", activebackground="#5a5ace",
                  command=self._validate_and_proceed).pack(pady=(20, 0))

    # ---------- logic ----------
    def _validate_and_proceed(self):
        name  = self.name_var.get().strip()
        email = self.email_var.get().strip()
        dob   = self.dob_var.get().strip()

        if not(name and email and dob):
            self._flash("All fields required!")
            return

        try:
            datetime.strptime(dob, "%d-%m-%Y")
        except ValueError:
            self._flash("DOB format: DD-MM-YYYY")
            return

        # Jump directly to face registration
        self.on_proceed(name, email, dob)


    def _flash(self, msg):
        # simple red flash message inside the form
        tk.Label(self, text=msg, fg="#e24562", bg="black",
                 font=("Segoe UI", 9, "bold")).place(relx=0.5, rely=0.2, anchor="c")
        self.after(2000, lambda: self.winfo_children()[-1].destroy())
