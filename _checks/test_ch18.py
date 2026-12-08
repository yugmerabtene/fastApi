import asyncio

from fastapi import Depends, FastAPI
from fastapi.concurrency import run_in_threadpool
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/async")
async def async_route():
    await asyncio.sleep(0)
    return {"type": "async"}


@app.get("/sync")
def sync_route():
    return {"type": "sync"}


async def dep():
    await asyncio.sleep(0)
    return "dep"


@app.get("/dep")
async def with_dep(value: str = Depends(dep)):
    return {"value": value}


def blocking_io():
    return "io done"


@app.get("/threadpool")
async def threadpool():
    result = await run_in_threadpool(blocking_io)
    return {"result": result}


def test_ch18():
    client = TestClient(app)

    assert client.get("/async").json() == {"type": "async"}
    assert client.get("/sync").json() == {"type": "sync"}
    assert client.get("/dep").json() == {"value": "dep"}
    assert client.get("/threadpool").json() == {"result": "io done"}

    print("ch18 OK")
