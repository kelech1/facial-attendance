# main.py
from database import init_db
from enrolment import enrol_student
from recognition import run_attendance_session
from reports import export_csv

if __name__ == "__main__":
    init_db()

    
    # enrol_student("S001", "Kelechi Henry", "HND Computer Science")

    run_attendance_session()

    # Uncomment to export:
    # export_csv("MON_AM_L101")