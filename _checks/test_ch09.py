from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

app = FastAPI()


class UnicornException(Exception):
    def __init__(self, name: str):
        self.name = name


@app.exception_handler(UnicornException)
async def unicorn_exception_handler(request: Request, exc: UnicornException):
    return JSONResponse(
        status_code=418,
        content={"message": f"Oups ! {exc.name} a fait une bêtise."},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"message": "Données invalides", "errors": exc.errors()},
    )


@app.get("/items/{item_id}")
def read_item(item_id: int):
    if item_id == 404:
        raise HTTPException(
            status_code=404,
            detail="Item introuvable",
            headers={"X-Error": "not-found"},
        )
    return {"item_id": item_id}


@app.get("/unicorns/{name}")
def read_unicorn(name: str):
    if name == "yolo":
        raise UnicornException(name=name)
    return {"unicorn_name": name}


@app.get("/forbid/")
def forbid():
    raise HTTPException(status_code=403, detail="Accès interdit")


def test_ch09():
    client = TestClient(app)

    assert client.get("/items/5").json() == {"item_id": 5}

    r = client.get("/items/404")
    assert r.status_code == 404
    assert r.json() == {"detail": "Item introuvable"}
    assert r.headers["x-error"] == "not-found"

    r = client.get("/items/abc")  # validation error -> custom handler
    assert r.status_code == 422
    assert r.json()["message"] == "Données invalides"
    assert "errors" in r.json()

    r = client.get("/unicorns/yolo")
    assert r.status_code == 418
    assert "a fait une bêtise" in r.json()["message"]

    assert client.get("/forbid/").status_code == 403

    print("ch09 OK")
