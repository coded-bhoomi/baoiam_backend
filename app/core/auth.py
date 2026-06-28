from datetime import datetime, timedelta
import os
import random
import requests
from jose import jwt
from fastapi import HTTPException, status

SECRET_KEY = os.getenv("SECRET_KEY", "temporary_secret_key_for_dev")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def generate_otp() -> str:
    return str(random.randint(100000, 999999))


def send_otp_msg91(phone: str, otp: str) -> bool:
    url = "https://api.msg91.com/api/v5/otp"
    payload = {
        "mobile": f"91{phone}",
        "otp": otp,
        "template_id": os.getenv("MSG91_TEMPLATE_ID"),
        "authkey": os.getenv("MSG91_API_KEY"),
    }
    response = requests.post(url, json=payload)
    return response.status_code == 200


def is_otp_valid(otp_record) -> bool:
    if otp_record.is_used:
        return False
    if otp_record.expires_at < datetime.utcnow():
        return False
    return True


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str, db=None):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    return user_id