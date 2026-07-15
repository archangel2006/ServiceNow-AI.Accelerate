from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# security: hash a plaintext password for storage -------------------------

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


# security: verify a plaintext password against its hash ------------------

def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


# security: issue a signed JWT containing user id + role ------------------

def create_token(user_id: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=8),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


# security: decode + validate a JWT, returns None if invalid --------------

def decode_token(token: str):
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except Exception:
        return None