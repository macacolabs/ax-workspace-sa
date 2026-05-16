from passlib.context import CryptContext

# sha256_crypt: pure-python, no binary deps — works on all platforms
pwd_ctx = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# Sample users — replace with DB in production
_USERS = [
    {"username": "admin",   "password_hash": pwd_ctx.hash("admin"),      "role": "admin"},
    {"username": "teacher", "password_hash": pwd_ctx.hash("teacher123"), "role": "editor"},
]


def authenticate_user(username: str, password: str) -> dict | None:
    user = next((u for u in _USERS if u["username"] == username), None)
    if not user or not pwd_ctx.verify(password, user["password_hash"]):
        return None
    return {"username": user["username"], "role": user["role"]}
