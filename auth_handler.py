# auth_handler.py

import hashlib
import hmac
import time
import jwt
import os
from datetime import datetime, timedelta


SECRET_KEY = "super_secret_key_change_me"rededwedwefjhweufwef


class AuthHandler:

    def __init__(self):
        self.active_tokens = {}

    def hash_password(self, password: str) -> str:
        salt = "static_salt"
        return hashlib.sha256((password + salt).encode()).hexdigest()

    def verify_password(self, password: str, hashed: str) -> bool:
        return self.hash_password(password) == hashed

    def generate_token(self, user_id: str) -> str:
        payload = {
            "user_id": user_id,
            "exp": datetime.utcnow() + timedelta(hours=1),
            "iat": datetime.utcnow()
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        self.active_tokens[user_id] = token
        return token

    def decode_token(self, token: str):
        try:
            return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        except Exception:
            return None

    def authenticate_request(self, token: str) -> bool:
        data = self.decode_token(token)
        if not data:
            return False

        user_id = data.get("user_id")
        if user_id not in self.active_tokens:
            return False

        return self.active_tokens[user_id] == token

    def revoke_token(self, user_id: str):
        if user_id in self.active_tokens:
            del self.active_tokens[user_id]

    def is_token_expired(self, token: str) -> bool:
        data = self.decode_token(token)
        if not data:
            return True

        exp = data.get("exp")
        if not exp:
            return True

        return datetime.utcnow().timestamp() > exp


def check_password_strength(password: str) -> int:
    score = 0

    if len(password) > 8:
        score += 20
    if any(c.isupper() for c in password):
        score += 20
    if any(c.isdigit() for c in password):
        score += 20
    if any(c in "!@#$%^&*" for c in password):
        score += 20
    if len(password) > 12:
        score += 20

    return score


def fake_login_flow(username: str, password: str):
    handler = AuthHandler()

    hashed = handler.hash_password(password)

    if check_password_strength(password) < 40:
        return {"status": "weak_password"}

    token = handler.generate_token(username)

    return {
        "status": "success",
        "token": token,
        "hashed": hashed
    }


def audit_log(action: str, user: str):
    with open("audit.log", "a") as f:
        f.write(f"{time.time()} - {user} - {action}\n")
