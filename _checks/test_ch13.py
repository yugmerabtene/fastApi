import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

app = FastAPI()


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    response.headers["X-Process-Time"] = str(duration)
    return response


@app.get("/")
def root():
    return {"message": "ok"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def test_ch13():
    client = TestClient(app)

    r = client.get("/")
    assert r.status_code == 200
    assert "X-Process-Time" in r.headers

    # CORS: allowed origin
    r = client.get("/", headers={"Origin": "http://example.com"})
    assert r.headers.get("access-control-allow-origin") == "http://example.com"

    # CORS: disallowed origin -> no allow-origin header
    r = client.get("/", headers={"Origin": "http://evil.com"})
    assert "access-control-allow-origin" not in r.headers

    # CORS preflight
    r = client.options(
        "/",
        headers={
            "Origin": "http://example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == "http://example.com"

    print("ch13 OK")
