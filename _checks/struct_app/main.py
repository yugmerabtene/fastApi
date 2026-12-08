"""Exemple d'application FastAPI découpée en routeurs.

Montre l'intérêt d'un fichier main.py léger : il assemble les routeurs, tandis
que chaque routeur garde ses routes.
"""

from fastapi import FastAPI

from .routers import items, users

app = FastAPI()
app.include_router(users.router)
app.include_router(items.router)
