"""API minimale de démonstration avec SQLAlchemy.

Les routes montrent le cycle complet : création, lecture et liste d'items.
"""

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db
from .models import Base

# Crée les tables si elles n'existent pas. Pour un vrai projet, on utiliserait
# plutôt des migrations (Alembic).
Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post("/items/", response_model=schemas.ItemRead, status_code=201)
def creer_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    """Crée un item et renvoie l'objet enregistré avec son id."""
    obj = models.ItemDB(nom=item.nom, prix=item.prix)
    db.add(obj)
    db.commit()
    # refresh recharge l'objet pour récupérer l'id généré par la base.
    db.refresh(obj)
    return obj


@app.get("/items/", response_model=list[schemas.ItemRead])
def lister_items(db: Session = Depends(get_db)):
    """Renvoie tous les items."""
    return db.scalars(select(models.ItemDB)).all()


@app.get("/items/{item_id}", response_model=schemas.ItemRead)
def lire_item(item_id: int, db: Session = Depends(get_db)):
    """Renvoie un item précis ou une erreur 404."""
    obj = db.get(models.ItemDB, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item introuvable")
    return obj
