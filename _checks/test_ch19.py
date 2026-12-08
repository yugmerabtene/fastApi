import socket
import subprocess
import sys
import time

import httpx


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def test_ch19_uvicorn_serves_app():
    port = free_port()
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "_checks.deploy_app:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ]
    )
    try:
        url = f"http://127.0.0.1:{port}/"
        response = None
        for _ in range(150):
            if proc.poll() is not None:
                raise RuntimeError("Le serveur uvicorn s'est arrêté prématurément")
            try:
                response = httpx.get(url, timeout=0.5)
                break
            except Exception:
                time.sleep(0.1)

        assert response is not None, "Le serveur n'a pas démarré à temps"
        assert response.status_code == 200, response.text
        assert response.json() == {"message": "deploy ok"}

        # documentation auto
        docs = httpx.get(f"http://127.0.0.1:{port}/docs", timeout=2)
        assert docs.status_code == 200

        print("ch19 OK")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
