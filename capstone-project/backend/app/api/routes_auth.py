from fastapi import APIRouter, HTTPException
from app.core.security import create_token, verify_password

router = APIRouter()

# route: exchange credentials for a JWT carrying the user's role --------------
@router.post("/login")
def login(email: str, password: str):
    # look up user in db, verify_password(...), then:
    role = "analyst"  # or "manager", based on the looked-up user record
    token = create_token(user_id=email, role=role)
    return {"access_token": token, "role": role}