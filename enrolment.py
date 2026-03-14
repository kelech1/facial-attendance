# enrolment.py
import cv2
import face_recognition
import numpy as np
import sqlite3
import io
from s3_client import upload_image, upload_encoding
from database import DB_PATH

def enrol_student(student_id: str, full_name: str, course: str):
    print(f"\n[Enrolment] Starting enrolment for {full_name}...")
    print("[Enrolment] Look directly at the camera. Press SPACE to capture.")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        raise RuntimeError("Could not open webcam. Check it is connected and not in use.")

    while True:
        ret, frame = cap.read()
        if not ret:
            raise RuntimeError("Failed to read frame from webcam.")

        cv2.imshow(f"Enrolling: {full_name} — press SPACE to capture", frame)

        if cv2.waitKey(1) & 0xFF == ord(' '):
            captured_frame = frame.copy()
            break

    cap.release()
    cv2.destroyAllWindows()

    # Detect face in captured frame
    rgb_frame = cv2.cvtColor(captured_frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_frame)

    if not face_locations:
        raise ValueError("No face detected in the captured photo. Try again with better lighting and look directly at the camera.")

    if len(face_locations) > 1:
        raise ValueError(f"{len(face_locations)} faces detected. Only one person should be in frame during enrolment.")

    # Generate encoding
    encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]

    # Save photo temporarily, upload to S3, then clean up
    temp_path = f"/tmp/{student_id}.jpg"
    cv2.imwrite(temp_path, captured_frame)
    s3_key = upload_image(temp_path, student_id)

    # Serialise encoding and upload to S3
    buf = io.BytesIO()
    np.save(buf, encoding)
    upload_encoding(student_id, buf.getvalue())

    # Write student record to local DB
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT OR REPLACE INTO students (student_id, full_name, course, s3_photo_key)
        VALUES (?, ?, ?, ?)
    """, (student_id, full_name, course, s3_key))
    conn.commit()
    conn.close()

    print(f"[Enrolment] {full_name} enrolled successfully. Photo and encoding saved to S3.")


if __name__ == "__main__":
    enrol_student("S001", "Alice Johnson", "HND Computing")