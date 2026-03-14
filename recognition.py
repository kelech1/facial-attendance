import cv2
import face_recognition
import numpy as np
from encoding_cache import load_all_encodings
from database import mark_attendance

TOLERANCE = 0.50   # Lower = stricter. 0.6 is library default; 0.5 reduces false positives.
SESSION_ID = "MON_AM_L101"

def run_attendance_session():
    known_encodings, id_map = load_all_encodings()

    student_ids = list(known_encodings.keys())
    encoding_list = [known_encodings[sid] for sid in student_ids]

    cap = cv2.VideoCapture(0)
    print("[Session] Attendance session started. Press Q to end.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Scale down 4x for detection speed, then scale locations back up
        small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small, model="hog")
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        for enc, loc in zip(face_encodings, face_locations):
            distances = face_recognition.face_distance(encoding_list, enc)
            best_idx = np.argmin(distances)
            confidence = 1 - distances[best_idx]

            if distances[best_idx] < TOLERANCE:
                student_id = student_ids[best_idx]
                name = id_map[student_id]
                mark_attendance(student_id, SESSION_ID, float(confidence))
                label = f"{name}  ({confidence:.0%})"
                colour = (0, 200, 80)   # Green = recognised
            else:
                label = "Unknown"
                colour = (0, 0, 220)    # Red = unrecognised

            # Scale locations back to full frame
            top, right, bottom, left = [v * 4 for v in loc]
            cv2.rectangle(frame, (left, top), (right, bottom), colour, 2)
            cv2.putText(frame, label, (left, top - 10),
                        cv2.FONT_HERSHEY_DUPLEX, 0.6, colour, 1)

        cv2.imshow("Attendance Session", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()