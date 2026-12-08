from typing import Annotated

from fastapi import Cookie, FastAPI, File, Form, Header, UploadFile
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


@app.post("/login/")
def login(username: Annotated[str, Form()], password: Annotated[str, Form()]):
    return {"username": username}


class FormData(BaseModel):
    username: str
    password: str


@app.post("/login-model/")
def login_model(data: Annotated[FormData, Form()]):
    return data


@app.post("/files/")
async def create_file(file: Annotated[bytes, File()]):
    return {"size": len(file)}


@app.post("/uploadfile/")
async def create_upload_file(file: Annotated[UploadFile, File()]):
    content = await file.read()
    return {"filename": file.filename, "content": content.decode()}


@app.post("/files-multi/")
async def multi(files: Annotated[list[UploadFile], File()]):
    return {"count": len(files)}


@app.get("/headers/")
def read_headers(x_token: Annotated[str | None, Header()] = None):
    return {"x_token": x_token}


@app.get("/cookies/")
def read_cookie(session: Annotated[str | None, Cookie()] = None):
    return {"session": session}


def test_ch10():
    client = TestClient(app)

    r = client.post("/login/", data={"username": "bob", "password": "s"})
    assert r.status_code == 200, r.text
    assert r.json() == {"username": "bob"}

    r = client.post("/login-model/", data={"username": "bob", "password": "s"})
    assert r.status_code == 200, r.text
    assert r.json() == {"username": "bob", "password": "s"}

    r = client.post("/files/", files={"file": ("a.txt", b"hello", "text/plain")})
    assert r.status_code == 200, r.text
    assert r.json() == {"size": 5}

    r = client.post("/uploadfile/", files={"file": ("a.txt", b"hello", "text/plain")})
    assert r.status_code == 200, r.text
    assert r.json() == {"filename": "a.txt", "content": "hello"}

    r = client.post(
        "/files-multi/",
        files=[("files", ("a.txt", b"a", "text/plain")), ("files", ("b.txt", b"bb", "text/plain"))],
    )
    assert r.status_code == 200, r.text
    assert r.json() == {"count": 2}

    # header x_token -> header "x-token"
    r = client.get("/headers/", headers={"x-token": "foo"})
    assert r.json() == {"x_token": "foo"}

    # cookie
    client.cookies.set("session", "abc")
    r = client.get("/cookies/")
    assert r.json() == {"session": "abc"}
    client.cookies.clear()

    print("ch10 OK")
