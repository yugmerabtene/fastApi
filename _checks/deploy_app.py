"""Petite application utilisée dans le chapitre sur le déploiement."""

from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    """Route de vérification après déploiement."""
    return {"message": "deploy ok"}
