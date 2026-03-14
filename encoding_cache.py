import numpy as np
import io
import boto3
import os
import sqlite3
from s3_client import s3, BUCKET

_cache: dict[str, np.ndarray] = {}   # { student_id: encoding_array }
_id_map: dict[str, str] = {}          # { student_id: full_name }

def load_all_encodings():
    """Pull all encodings from S3 and warm the in-memory cache."""
    _cache.clear()
    _id_map.clear()

    # Get student names from local DB
    conn = sqlite3.connect("attendance.db")
    rows = conn.execute("SELECT student_id, full_name FROM students").fetchall()
    conn.close()
    _id_map.update({r[0]: r[1] for r in rows})


    for student_id in _id_map:
        try:
            obj = s3.get_object(Bucket=BUCKET, Key=f"encodings/{student_id}.npy")
            buf = io.BytesIO(obj['Body'].read())
            _cache[student_id] = np.load(buf)
        except Exception as e:
            print(f"[Cache] Warning: could not load encoding for {student_id}: {e}")

    print(f"[Cache] Loaded {len(_cache)} encodings.")
    return _cache, _id_map