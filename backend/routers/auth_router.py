from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel
import hashlib, secrets, json
from pathlib import Path
from typing import Optional

router = APIRouter(prefix="/api/auth", tags=["auth"])

USERS_FILE = Path(__file__).parent.parent / "data" / "users.json"
SESSIONS: dict[str, str] = {}  # session_token → username（内存存储，重启后清空）


def _load_users() -> dict:
    if not USERS_FILE.exists():
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        USERS_FILE.write_text("{}")
    return json.loads(USERS_FILE.read_text(encoding="utf-8"))


def _save_users(users: dict):
    USERS_FILE.write_text(
        json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _hash_pw(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _get_user(users: dict, username: str) -> dict | None:
    val = users.get(username)
    if val is None:
        return None
    # 兼容旧格式（值为字符串密码哈希）
    if isinstance(val, str):
        return {"password": val, "scene_type": "historical"}
    return val


class AuthBody(BaseModel):
    username: str
    password: str
    scene_type: Optional[str] = "historical"
    scenic_spot_id: Optional[str] = None


@router.post("/register")
def register(body: AuthBody, response: Response):
    users = _load_users()
    if body.username in users:
        raise HTTPException(status_code=409, detail="用户名已被注册")
    users[body.username] = {
        "password":       _hash_pw(body.password),
        "scene_type":     body.scene_type or "historical",
        "scenic_spot_id": body.scenic_spot_id,
    }
    _save_users(users)
    token = secrets.token_hex(32)
    SESSIONS[token] = body.username
    response.set_cookie("session", token, httponly=True, samesite="lax", max_age=86400 * 7)
    return {"username": body.username, "scene_type": users[body.username]["scene_type"], "scenic_spot_id": body.scenic_spot_id}


@router.post("/login")
def login(body: AuthBody, response: Response):
    users = _load_users()
    user = _get_user(users, body.username)
    if not user or user["password"] != _hash_pw(body.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = secrets.token_hex(32)
    SESSIONS[token] = body.username
    response.set_cookie("session", token, httponly=True, samesite="lax", max_age=86400 * 7)
    return {"username": body.username, "scene_type": user["scene_type"], "scenic_spot_id": user.get("scenic_spot_id")}


@router.get("/me")
def me(request: Request):
    token = request.cookies.get("session")
    username = SESSIONS.get(token) if token else None
    if not username:
        raise HTTPException(status_code=401, detail="未登录")
    users = _load_users()
    user = _get_user(users, username)
    return {
        "username":       username,
        "scene_type":     user["scene_type"] if user else "historical",
        "scenic_spot_id": user.get("scenic_spot_id") if user else None,
    }


@router.post("/logout")
def logout(request: Request, response: Response):
    token = request.cookies.get("session")
    if token:
        SESSIONS.pop(token, None)
    response.delete_cookie("session")
    return {"ok": True}
