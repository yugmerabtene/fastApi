"""Routes des items pour l'exemple d'architecture."""

from fastapi import APIRouter

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/")
def list_items():
    """Liste simplifiée, sans base de données."""
    return [{"nom": "A"}]


@router.get("/{item_id}")
def get_item(item_id: int):
    """Renvoie l'identifiant reçu ; montre la conversion automatique en int."""
    return {"item_id": item_id}
