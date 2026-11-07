# access_folder.py
import cv2
import tkinter as tk
import face_recognition
import pickle
import os
from pathlib import Path
from cryptography.fernet import Fernet
from dotenv import load_dotenv

          
def access_faces(self):
    folder_path = "pkls"  # folder inside your current directory

    for file in os.listdir(folder_path):
        if file.endswith(".pkl"):
            file_path = os.path.join(folder_path, file)
            with open(file_path, "rb") as f:
                registered_face = pickle.load(f)


    # Load key from .env (never generate a new one: it could not decrypt existing files)
    load_dotenv(Path(__file__).parent / ".env")
    key = os.getenv("FERNET_KEY")
    if not key:
        raise RuntimeError("FERNET_KEY missing from .env")

    fernet = Fernet(key.strip().encode())

    # Facial recognition
    cam = cv2.VideoCapture(0)
    print("Looking for face. Press 'q' to quit.")#check here for the correction.

    match_found = False
    while True:
        ret, frame = cam.read()
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        faces = face_recognition.face_encodings(small_frame)
        if faces:
            result = face_recognition.compare_faces([registered_face], faces[0])
            if result[0]:
                label = tk.Label(text="FACE MATCHED!! ACCESS GRANTED.", fg="green", bg="black",
                             font=("Segoe UI", 32, "bold"))
                label.pack(fill="both",expand=True)
                def start_blink(lbl):
                    lbl.after(500, lambda: [
                    lbl.config(fg="black" if lbl.cget("fg") == "green" else "green"),
                    start_blink(lbl)
                    ])
                start_blink(label)  # start blinking
                print("Face match. Access granted.")
                match_found = True
                break
            else:
                label3 = tk.Label(text="FACE DOES NOT MATCH. \n ACCESS DENIED!", fg="red", bg="black",
                             font=("Segoe UI", 32, "bold"))
                label3.pack(fill="both",expand=True)
                def start_blink(lbl):
                    lbl.after(500, lambda: [
                    lbl.config(fg="black" if lbl.cget("fg") == "red" else "red"),
                    start_blink(lbl)
                    ])
                start_blink(label3)
                print("Face does not match.")
                break
            
        else:
            label2 = tk.Label(text="NO FACE DETECTED. ACCESS DENIED!", fg="blue", bg="black",
                             font=("Segoe UI", 32, "bold"))
            label2.pack(fill="both",expand=True)
            def start_blink(lbl):
                    lbl.after(500, lambda: [
                    lbl.config(fg="black" if lbl.cget("fg") == "blue" else "blue"),
                    start_blink(lbl)
                    ])
            start_blink(label2)
            print("no face detected.")
            break
            
        cv2.imshow("Face Login", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()

    # Decrypt if matched
    if match_found:
        # Ensure encrypted folder exists
        os.makedirs("protected_folder", exist_ok=True)
        for filename in os.listdir("protected_folder_encrypted"):
            with open(f"protected_folder_encrypted/{filename}", "rb") as ef:
                encrypted = ef.read()
            decrypted = fernet.decrypt(encrypted)
            with open(f"protected_folder/{filename}", "wb") as df:
                df.write(decrypted)
        print("Folder decrypted.")
        #self.after(2000,self.on_detection)
        #def _finish(self):
            #self.on_detection()

    else:
        return None
        
        


