"""Point d'entrée de l'API Todo MongoDB.

Le module assemble l'application FastAPI, branche le routeur des tâches et
déclare deux routes simples : l'accueil et la vérification de santé.
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from pymongo.database import Database

from .database import create_indexes, get_db
from .routers import taches


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Exécute le code de démarrage et d'arrêt de l'application.

    Les index sont créés au démarrage. Le "yield" sépare la phase de démarrage
    de la phase d'arrêt (ici, rien à libérer explicitement).
    """
    create_indexes(get_db())
    yield


app = FastAPI(
    title="Todo API MongoDB",
    description="API de tâches avec FastAPI et MongoDB",
    version="1.0.0",
    lifespan=lifespan,
)

# Toutes les routes du routeur sont ajoutées sous /taches.
app.include_router(taches.router)


@app.get("/")
def racine():
    """Route d'accueil pour vérifier que l'API répond."""
    return {"message": "Todo API MongoDB"}


@app.get("/health")
def sante(db: Database = Depends(get_db)):
    """Vérifie que MongoDB est joignable.

    Une erreur de connexion est traduite en 503 pour que le client sache que
    le problème vient de la base et non de la route.
    """
    try:
        db.list_collection_names()
    except Exception as erreur:
        raise HTTPException(
            status_code=503, detail="MongoDB indisponible"
        ) from erreur
    return {"status": "ok", "base": db.name}
