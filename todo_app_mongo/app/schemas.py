from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TacheCreate(BaseModel):
    titre: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool = False
    priorite: int = Field(default=1, ge=1, le=5)


class TacheUpdate(BaseModel):
    titre: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool | None = None
    priorite: int | None = Field(default=None, ge=1, le=5)

    @field_validator("titre", "terminee", "priorite")
    @classmethod
    def refuser_none(cls, valeur):
        if valeur is None:
            raise ValueError("valeur nulle interdite")
        return valeur


class TacheRead(BaseModel):
    id: str
    titre: str
    description: str | None
    terminee: bool
    priorite: int
    creee_le: datetime
    maj_le: datetime


class TacheStats(BaseModel):
    total: int
    terminees: int
    en_cours: int
    par_priorite: dict[str, int]
