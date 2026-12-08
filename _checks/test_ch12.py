from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.testclient import TestClient
from passlib.context import CryptContext
from pydantic import BaseModel

SECRET_KEY = "change-me-with-a-long-random-secret-key-please-32b"
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()


class Token(BaseModel):
    access_token: str
    token_type: str


class User(BaseModel):
    username: str
    hashed_password: str


fake_users = {
    "alice": User(username="alice", hashed_password=pwd_context.hash("wonderland"))
}


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def authenticate(username: str, password: str):
    user = fake_users.get(username)
    if user and verify_password(password, user.hashed_password):
        return user


def create_access_token(data: dict, expires_minutes: int = 15) -> str:
    to_encode = data.copy()
    to_encode["exp"] = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    cred_exc = HTTPException(
        status_code=401,
        detail="Identifiants invalides",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise cred_exc
    except jwt.PyJWTError:
        raise cred_exc
    user = fake_users.get(username)
    if user is None:
        raise cred_exc
    return user


@app.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate(form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Nom d'utilisateur ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user.username})
    return Token(access_token=token, token_type="bearer")


@app.get("/users/me")
def me(current: Annotated[User, Depends(get_current_user)]):
    return {"username": current.username}


def test_ch12():
    client = TestClient(app)

    # get a token
    r = client.post("/token", data={"username": "alice", "password": "wonderland"})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    assert r.json()["token_type"] == "bearer"

    # use the token
    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200, r.text
    assert r.json() == {"username": "alice"}

    # wrong password
    r = client.post("/token", data={"username": "alice", "password": "wrong"})
    assert r.status_code == 401

    # no token
    assert client.get("/users/me").status_code == 401

    # invalid token
    r = client.get("/users/me", headers={"Authorization": "Bearer invalid.token.here"})
    assert r.status_code == 401

    print("ch12 OK")
