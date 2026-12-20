"""
auth.py - Connexion, jetons et contrôle des rôles
=================================================
- Mots de passe : jamais stockés en clair, hachés avec scrypt (bibliothèque standard Python).
- Session : jeton JWT signé (HS256), valable TOKEN_MINUTES.
- Rôles : admin (tout), hr (tout, noms inclus), manager (sans les noms d'employés).
- Le rôle est relu dans la base à chaque requête : désactiver un compte prend effet tout de suite.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from config import DB_PATH, JWT_SECRET, TOKEN_MINUTES

ROLES = ("admin", "hr", "manager")
ALGORITHM = "HS256"

# ---------------------------------------------------------------- base de données ---


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               username TEXT NOT NULL UNIQUE,
               password_hash TEXT NOT NULL,
               role TEXT NOT NULL CHECK (role IN ('admin','hr','manager')),
               is_active INTEGER NOT NULL DEFAULT 1,
               created_at TEXT NOT NULL
           )"""
    )
    return conn


def get_user(username: str | None):
    if not username:
        return None
    with closing(_connect()) as conn:
        return conn.execute("SELECT * FROM users WHERE username = ?", (username.lower(),)).fetchone()


def create_user(username: str, password: str, role: str) -> None:
    if role not in ROLES:
        raise ValueError(f"Rôle invalide : {role}")
    with closing(_connect()) as conn:
        conn.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            (username.lower(), hash_password(password), role, datetime.now(timezone.utc).isoformat()),
        )
        conn.commit()


def update_user(username: str, password: str | None = None, active: bool | None = None, role: str | None = None) -> bool:
    with closing(_connect()) as conn:
        if not conn.execute("SELECT 1 FROM users WHERE username = ?", (username.lower(),)).fetchone():
            return False
        if password is not None:
            conn.execute("UPDATE users SET password_hash = ? WHERE username = ?", (hash_password(password), username.lower()))
        if active is not None:
            conn.execute("UPDATE users SET is_active = ? WHERE username = ?", (int(active), username.lower()))
        if role is not None:
            if role not in ROLES:
                raise ValueError(f"Rôle invalide : {role}")
            conn.execute("UPDATE users SET role = ? WHERE username = ?", (role, username.lower()))
        conn.commit()
        return True


# ---------------------------------------------------------------- mots de passe -----

_N, _R, _P = 2**14, 8, 1


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, n, r, p, salt, digest = stored.split("$")
        candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p))
        return hmac.compare_digest(candidate, bytes.fromhex(digest))
    except (ValueError, TypeError):
        return False


# Sert à faire durer le calcul autant pour un identifiant inconnu que pour un mot de passe faux
_DUMMY_HASH = hash_password("dummy-password-for-timing")

# ---------------------------------------------------------------- anti force brute ---

MAX_FAILURES = 5
LOCK_SECONDS = 300
_failures: dict[str, tuple[int, float]] = {}


def _lock_key(request: Request, username: str) -> str:
    host = request.client.host if request.client else "?"
    return f"{host}|{username.lower()}"


def _check_locked(key: str) -> None:
    count, until = _failures.get(key, (0, 0.0))
    if count >= MAX_FAILURES and time.time() < until:
        raise HTTPException(status_code=429, detail="Trop de tentatives. Réessayez dans quelques minutes.")
    if count >= MAX_FAILURES and time.time() >= until:
        _failures.pop(key, None)


def _record_failure(key: str) -> None:
    count, _ = _failures.get(key, (0, 0.0))
    _failures[key] = (count + 1, time.time() + LOCK_SECONDS)


# ---------------------------------------------------------------- jetons -------------


def create_token(username: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": username, "role": role, "iat": now, "exp": now + timedelta(minutes=TOKEN_MINUTES)}
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


_bearer = HTTPBearer(auto_error=False)


def get_current_user(creds: HTTPAuthorizationCredentials | None = Depends(_bearer)) -> dict:
    headers = {"WWW-Authenticate": "Bearer"}
    if creds is None:
        raise HTTPException(status_code=401, detail="Authentification requise.", headers=headers)
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Session expirée ou invalide.", headers=headers)
    user = get_user(payload.get("sub"))
    if user is None or not user["is_active"]:
        raise HTTPException(status_code=401, detail="Compte introuvable ou désactivé.", headers=headers)
    return {"username": user["username"], "role": user["role"]}


def require_roles(*allowed: str):
    def checker(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] not in allowed:
            raise HTTPException(status_code=403, detail="Accès refusé : votre rôle ne permet pas cette action.")
        return user

    return checker


# ---------------------------------------------------------------- routes -------------

router = APIRouter(prefix="/api/auth", tags=["Authentification"])


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


@router.post("/login")
def login(payload: LoginRequest, request: Request):
    key = _lock_key(request, payload.username)
    _check_locked(key)
    user = get_user(payload.username)
    ok = verify_password(payload.password, user["password_hash"] if user else _DUMMY_HASH)
    if not (user and ok and user["is_active"]):
        _record_failure(key)
        # Même message dans tous les cas : on ne révèle pas si l'identifiant existe
        raise HTTPException(status_code=401, detail="Identifiant ou mot de passe incorrect.")
    _failures.pop(key, None)
    return {
        "access_token": create_token(user["username"], user["role"]),
        "token_type": "bearer",
        "expires_in": TOKEN_MINUTES * 60,
        "user": {"username": user["username"], "role": user["role"]},
    }


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return user
