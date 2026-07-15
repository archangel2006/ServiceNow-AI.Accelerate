from fastapi import Depends, HTTPException, Header
from app.core.security import decode_token
from app.db.session import get_db

# dependency: extracts + validates the current user from the auth header --

def get_current_user(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload  # { "sub": user_id, "role": "analyst" | "manager" }


# dependency: restricts a route to a specific role (RBAC gate) ------------

def require_role(role: str):
    def checker(user=Depends(get_current_user)):
        if user["role"] != role:
            raise HTTPException(status_code=403, detail=f"Requires {role} role")
        return user
    return checker