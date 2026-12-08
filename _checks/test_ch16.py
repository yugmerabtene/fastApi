from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI
from fastapi.testclient import TestClient

state = {"started": False, "stopped": False, "logs": []}


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["started"] = True
    yield
    state["stopped"] = True


app = FastAPI(lifespan=lifespan)


def envoyer_email(message: str):
    state["logs"].append(message)


@app.post("/notify/{email}")
def notify(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(envoyer_email, f"email envoyé à {email}")
    return {"message": "accepté"}


@app.get("/state")
def get_state():
    return state


def test_ch16():
    state["started"] = False
    state["stopped"] = False
    state["logs"] = []

    with TestClient(app) as client:
        assert state["started"] is True
        assert state["stopped"] is False

        r = client.post("/notify/bob@example.com")
        assert r.status_code == 200, r.text
        assert r.json() == {"message": "accepté"}
        # background task ran before the response completed (TestClient waits)
        assert state["logs"] == ["email envoyé à bob@example.com"]

    assert state["stopped"] is True

    print("ch16 OK")
