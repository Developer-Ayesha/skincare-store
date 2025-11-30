import jwt
from django.conf import settings
from datetime import datetime, timedelta
import json


def create_jwt(payload, expires_minutes=60 * 24):
    data = payload.copy()
    exp = datetime.utcnow() + timedelta(minutes=expires_minutes)
    data.update({"exp": exp})
    token = jwt.encode(data, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


def decode_jwt(token):
    try:
        data = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return data
    except Exception:
        return None
