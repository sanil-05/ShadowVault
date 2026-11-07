#lock_folder.py
#import os
#from cryptography.fernet import Fernet

#key = open("secret.key", "rb").read()
#fernet = Fernet(key)

#for filename in os.listdir("protected_folder"):
    #with open(f"protected_folder/{filename}", "rb") as df:
        #data = df.read()
    #encrypted = fernet.encrypt(data)
    #with open(f"protected_folder_encrypted/{filename}", "wb") as ef:
        #ef.write(encrypted)
#print("Folder re-encrypted.")


import os
from cryptography.fernet import Fernet
import shutil
from pathlib import Path
from dotenv import load_dotenv

original_folder = "protected_folder"
encrypted_folder = "protected_folder_encrypted"

# Load encryption key from .env
load_dotenv(Path(__file__).parent / ".env")
key = os.getenv("FERNET_KEY")
if not key:
    raise RuntimeError("FERNET_KEY missing from .env")
fernet = Fernet(key.strip().encode())

# Ensure encrypted folder exists
os.makedirs(encrypted_folder, exist_ok=True)

# Encrypt each file and save in encrypted folder
for filename in os.listdir(original_folder):
    filepath = os.path.join(original_folder, filename)
    if os.path.isfile(filepath):
        with open(filepath, "rb") as f:
            data = f.read()
        encrypted_data = fernet.encrypt(data)

        #enc_file_path = os.path.join(encrypted_folder, filename + ".enc")
        with open(os.path.join(encrypted_folder, filename ), "wb") as ef:
            ef.write(encrypted_data)

# Delete the original folder completely
shutil.rmtree(original_folder)

print("✅ Folder locked. Files encrypted and original files removed.")
