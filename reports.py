import sqlite3
import csv
from datetime import date



def export_csv(session_id: str, output_path: str = None):
    output_path = output_path or f"attendance_{session_id}_{date.today()}.csv"
    conn = sqlite3.connect("attendance.db")
    rows = conn.execute("""
        SELECT s.student_id, s.full_name, s.course,
               a.timestamp, a.session_id, ROUND(a.confidence * 100, 1) as pct
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE a.session_id = ?
        ORDER BY s.full_name
    """, (session_id,)).fetchall()
    conn.close()

    

    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Student ID", "Name", "Course", "Timestamp", "Session", "Confidence %"])
        writer.writerows(rows)

    print(f"[Report] Exported {len(rows)} records to {output_path}")