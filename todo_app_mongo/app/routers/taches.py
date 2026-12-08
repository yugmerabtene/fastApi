"""Routes CRUD pour les tâches.

Chaque route reçoit une connexion MongoDB via la dépendance get_db. Les
documents sont convertis en dictionnaires adaptés à Pydantic avant d'être
renvoyés.
"""

import re
from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import ReturnDocument
from pymongo.database import Database

from ..database import get_db
from ..schemas import TacheCreate, TacheRead, TacheStats, TacheUpdate

# Toutes les routes de ce fichier commencent par /taches.
router = APIRouter(prefix="/taches", tags=["taches"])


def tache_depuis_document(document: dict[str, Any]) -> dict[str, Any]:
    """Transforme un document MongoDB en dictionnaire compatible avec TacheRead.

    MongoDB utilise "_id" et un ObjectId ; l'API expose "id" sous forme de
    chaîne, plus simple à manipuler côté client.
    """
    return {
        "id": str(document["_id"]),
        "titre": document["titre"],
        "description": document.get("description"),
        "terminee": document["terminee"],
        "priorite": document["priorite"],
        "creee_le": document["creee_le"],
        "maj_le": document["maj_le"],
    }


def identifiant(tache_id: str) -> ObjectId:
    """Valide un identifiant reçu dans l'URL et le convertit en ObjectId."""
    if not ObjectId.is_valid(tache_id):
        raise HTTPException(status_code=400, detail="identifiant invalide")
    return ObjectId(tache_id)


@router.post("/", response_model=TacheRead, status_code=201)
def creer_tache(tache: TacheCreate, db: Database = Depends(get_db)):
    """Crée une tâche et renvoie le document complet."""
    maintenant = datetime.now(timezone.utc)
    document = tache.model_dump()
    # Les dates sont ajoutées par le serveur, pas par le client.
    document["creee_le"] = maintenant
    document["maj_le"] = maintenant

    resultat = db["taches"].insert_one(document)
    # On ajoute l'_id généré pour pouvoir construire la réponse.
    document["_id"] = resultat.inserted_id
    return tache_depuis_document(document)


@router.get("/stats", response_model=TacheStats)
def statistiques(db: Database = Depends(get_db)):
    """Renvoie des compteurs globaux et par priorité."""
    collection = db["taches"]
    total = collection.count_documents({})
    terminees = collection.count_documents({"terminee": True})
    return {
        "total": total,
        "terminees": terminees,
        "en_cours": total - terminees,
        "par_priorite": {
            str(priorite): collection.count_documents({"priorite": priorite})
            for priorite in range(1, 6)
        },
    }


@router.get("/", response_model=list[TacheRead])
def lister_taches(
    terminee: bool | None = None,
    priorite_min: int | None = Query(default=None, ge=1, le=5),
    q: str | None = Query(default=None, min_length=1, max_length=100),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Database = Depends(get_db),
):
    """Liste les tâches avec filtres, recherche et pagination.

    - terminee : filtre exact sur l'état ;
    - priorite_min : priorité minimale ;
    - q : recherche insensible à la casse dans le titre et la description ;
    - skip / limit : pagination.
    """
    filtre: dict[str, Any] = {}

    if terminee is not None:
        filtre["terminee"] = terminee
    if priorite_min is not None:
        filtre["priorite"] = {"$gte": priorite_min}
    if q:
        # re.escape évite d'interpréter les caractères spéciaux de la saisie
        # comme une expression régulière.
        motif = re.escape(q)
        filtre["$or"] = [
            {"titre": {"$regex": motif, "$options": "i"}},
            {"description": {"$regex": motif, "$options": "i"}},
        ]

    # Les tâches les plus récentes apparaissent en premier.
    curseur = (
        db["taches"]
        .find(filtre)
        .sort("creee_le", -1)
        .skip(skip)
        .limit(limit)
    )
    return [tache_depuis_document(document) for document in curseur]


@router.get("/{tache_id}", response_model=TacheRead)
def lire_tache(tache_id: str, db: Database = Depends(get_db)):
    """Renvoie une tâche à partir de son identifiant."""
    document = db["taches"].find_one({"_id": identifiant(tache_id)})
    if document is None:
        raise HTTPException(status_code=404, detail="tâche introuvable")
    return tache_depuis_document(document)


@router.patch("/{tache_id}", response_model=TacheRead)
def modifier_tache(
    tache_id: str,
    data: TacheUpdate,
    db: Database = Depends(get_db),
):
    """Modifie uniquement les champs fournis dans le corps de la requête."""
    # exclude_unset=True ignore les champs absents et ne renvoie que ceux
    # réellement envoyés par le client.
    modifications = data.model_dump(exclude_unset=True)
    if not modifications:
        raise HTTPException(status_code=400, detail="aucune modification")
    modifications["maj_le"] = datetime.now(timezone.utc)

    document = db["taches"].find_one_and_update(
        {"_id": identifiant(tache_id)},
        {"$set": modifications},
        return_document=ReturnDocument.AFTER,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="tâche introuvable")
    return tache_depuis_document(document)


@router.delete("/{tache_id}", status_code=204)
def supprimer_tache(tache_id: str, db: Database = Depends(get_db)):
    """Supprime une tâche et renvoie 204 sans corps."""
    resultat = db["taches"].delete_one({"_id": identifiant(tache_id)})
    if resultat.deleted_count == 0:
        raise HTTPException(status_code=404, detail="tâche introuvable")
    return None
