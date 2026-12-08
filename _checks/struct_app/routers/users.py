"""Routes des utilisateurs pour l'exemple d'architecture."""

from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/")
def list_users():
    """Liste simplifiée, sans base de données."""
    return [{"username": "alice"}]
