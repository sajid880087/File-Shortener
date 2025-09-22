import shortuuid
import os

def generate_short_code():
    return shortuuid.ShortUUID().random(length=6)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
