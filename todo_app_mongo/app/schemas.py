"""Schémas Pydantic de l'API.

Ils décrivent les données acceptées en entrée et renvoyées en sortie. FastAPI
s'en sert pour valider les requêtes et générer la documentation Swagger.
"""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TacheCreate(BaseModel):
    """Données nécessaires pour créer une tâche."""

    # Le titre est obligatoire et sa longueur est bornée.
    titre: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool = False
    # La priorité va de 1 (basse) à 5 (haute).
    priorite: int = Field(default=1, ge=1, le=5)


class TacheUpdate(BaseModel):
    """Champs modifiables d'une tâche.

    Tous les champs sont optionnels : un PATCH n'envoie que ce qui change.
    """

    titre: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool | None = None
    priorite: int | None = Field(default=None, ge=1, le=5)

    @field_validator("titre", "terminee", "priorite")
    @classmethod
    def refuser_none(cls, valeur):
        """Refuse un null explicite sur les champs qui ne peuvent pas l'être.

        Un champ absent reste autorisé : c'est ce qui distingue "non fourni"
        de "fourni avec la valeur null".
        """
        if valeur is None:
            raise ValueError("valeur nulle interdite")
        return valeur


class TacheRead(BaseModel):
    """Représentation d'une tâche renvoyée par l'API."""

    id: str
    titre: str
    description: str | None
    terminee: bool
    priorite: int
    creee_le: datetime
    maj_le: datetime


class TacheStats(BaseModel):
    """Statistiques agrégées sur les tâches."""

    total: int
    terminees: int
    en_cours: int
    # Les clés sont des chaînes car JSON n'accepte pas les clés entières.
    par_priorite: dict[str, int]
