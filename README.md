# Facial Recognition Attendance System

A Python-based attendance tracking system using facial recognition, rebuilt as part of my HND Computer Science Project.

## Overview
Automatically marks student attendance by recognising faces via webcam in real time. Student data and face encodings are stored persistently on AWS S3, with attendance records kept in a local SQLite database.

## System Architecture
- **Capture**: OpenCV webcam feed with preprocessing pipeline
- **Recognition**: `face_recognition` library (dlib-based 128-d face encodings)
- **Storage**: AWS S3 for photos and encodings, SQLite for attendance logs
- **Output**: Live bounding box overlay, CSV export, admin dashboard

## Tech Stack
- Python 3.11
- OpenCV
- face_recognition / dlib
- AWS S3 (boto3)
- SQLite

## Prerequisites
> Note: `dlib` requires Python 3.11 and cmake. See installation notes below.
```bash
brew install cmake openblas
pip install dlib --no-build-isolation
pip install -r requirements.txt
```

## Project Structure
```
facial-attendance/
├── main.py              # Entry point
├── s3_client.py         # AWS S3 interface
├── database.py          # SQLite schema and queries
├── enrolment.py         # Student registration flow
├── encoding_cache.py    # S3 encoding loader
├── recognition.py       # Core recognition loop
├── preprocessing.py     # Frame preprocessing pipeline
├── reports.py           # CSV export
├── requirements.txt
└── .env.example         # Template — never commit .env
```

## Setup
1. Clone the repo
2. Copy `.env.example` to `.env` and fill in your AWS credentials
3. Run `python database.py` to initialise the local database
4. Enrol a student: uncomment the enrolment line in `main.py`
5. Run `python main.py` to start an attendance session

## How It Works
Each webcam frame is downscaled 4x, converted BGR→RGB, and lighting-normalised via CLAHE before being passed to `face_recognition`. Detected face encodings are compared against a cached set loaded from S3 at session start using Euclidean distance. Matches below a 0.5 tolerance threshold are marked present in SQLite, with duplicate prevention per session.
