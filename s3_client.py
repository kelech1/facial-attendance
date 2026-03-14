
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client(
    's3',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    region_name=os.getenv('AWS_REGION')
)

BUCKET = os.getenv('S3_BUCKET_NAME')

def upload_image(file_path: str, student_id: str) -> str:
    key = f"registered_faces/{student_id}.jpg"
    s3.upload_file(file_path, BUCKET, key)
    return key

def download_encoding(student_id: str) -> bytes | None:
    try:
        obj = s3.get_object(Bucket=BUCKET, Key=f"encodings/{student_id}.npy")
        return obj['Body'].read()
    except s3.exceptions.NoSuchKey:
        return None

def upload_encoding(student_id: str, encoding_bytes: bytes):
    s3.put_object(Bucket=BUCKET, Key=f"encodings/{student_id}.npy", Body=encoding_bytes)