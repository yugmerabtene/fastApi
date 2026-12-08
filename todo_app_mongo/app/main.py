from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from pymongo.database import Database

from .database import create_indexes, get_db
from .routers import taches


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_indexes(get_db())
    yield


app = FastAPI(
    title="Todo API MongoDB",
    description="API de tâches avec FastAPI et MongoDB",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(taches.router)


@app.get("/")
def racine():
    return {"message": "Todo API MongoDB"}


@app.get("/health")
def sante(db: Database = Depends(get_db)):
    try:
        db.list_collection_names()
    except Exception as erreur:
        raise HTTPException(
            status_code=503, detail="MongoDB indisponible"
        ) from erreur
    return {"status": "ok", "base": db.name}
