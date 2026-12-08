"""Schémas Pydantic de l'exemple de tâches SQL."""

from pydantic import BaseModel


class ItemCreate(BaseModel):
    """Données acceptées pour créer un item."""

    nom: str
    prix: float


class ItemRead(BaseModel):
    """Item renvoyé par l'API."""

    id: int
    nom: str
    prix: float

    # Permet à Pydantic de lire directement un objet SQLAlchemy.
    model_config = {"from_attributes": True}
