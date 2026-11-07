import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import subprocess

class Dashboard(tk.Frame):
    def __init__(self, parent, username):
        super().__init__(parent, bg="black")
        self.username = username
        self._build_ui()

    def _build_ui(self):
        # Draw profile icon placeholder as a circle using Canvas
        canvas = tk.Canvas(self, width=60, height=60, bg="black", highlightthickness=0)
        canvas.place(relx=0.97, rely=0.05, anchor="ne")
        canvas.create_oval(5, 5, 55, 55, fill="#444", outline="white", width=2)

        # Username label
        name_label = tk.Label(self, text=self.username, fg="white", bg="black", font=("Segoe UI", 9))
        name_label.place(relx=0.97, rely=0.13, anchor="ne")

        # Button container
        container = tk.Frame(self, bg="black")
        container.place(relx=0.5, rely=0.5, anchor="center")

        # Style setup
        style = ttk.Style()
        style.configure("Red.TButton", foreground="red", background="red", font=("Segoe UI", 12), padding=10, relief="flat")
        style.map("Red.TButton", background=[('active', '#cc0000')])

        style.configure("Blue.TButton", foreground="blue", background="blue", font=("Segoe UI", 12), padding=10, relief="flat")
        style.map("Blue.TButton", background=[('active', '#0033cc')])

        style.configure("Orange.TButton", foreground="orange", background="orange", font=("Segoe UI", 12), padding=10, relief="flat")
        style.map("Orange.TButton", background=[('active', '#cc6600')])

        # Encrypt, Decrypt, Add User buttons
        ttk.Button(container, text="Encrypt File", style="Red.TButton", command=self.encrypt_file).pack(pady=10, ipadx=30)
        ttk.Button(container, text="Decrypt File", style="Blue.TButton", command=self.decrypt_file).pack(pady=10, ipadx=30)
        ttk.Button(container, text="Add User", style="Orange.TButton", command=self.add_user).pack(pady=10, ipadx=30)

    def decrypt_file(self):
        file_path = filedialog.askopenfilename(title="Select file to encrypt")
        if file_path:
            subprocess.Popen(["python", "access_folder.py", file_path])

        #subprocess.Popen(["python","access_folder.py"])
       

    def encrypt_file(self):
        subprocess.Popen(["python","lock_folder.py"])
        

    def add_user(self):
        print("➕ Add User clicked")
