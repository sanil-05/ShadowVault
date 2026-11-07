# register_face.py
import cv2
import face_recognition
import pickle

cam = cv2.VideoCapture(0)
print("Capturing your face. Press 'q' when ready.")
while True:
    ret, frame = cam.read()
    if not ret:
        print("Failed to capture image from camera.")
        break 
    cv2.imshow("Register Face", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()

#encodings = face_recognition.face_encodings(frame)

#for i, face in enumerate(encodings):
    #print(f"Face {i+1} encoding:")
    #print(face)


face_encoding = face_recognition.face_encodings(frame)
if face_encoding:
    face_encoding=face_encoding[0]
    with open("registered_face.pkl", "wb") as f:
        pickle.dump(face_encoding, f)
    print("Face Registered.")
else:
    print("No faces found")
