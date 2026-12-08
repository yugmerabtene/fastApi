from pydantic import BaseModel


class ItemCreate(BaseModel):
    nom: str
    prix: float


class ItemRead(BaseModel):
    id: int
    nom: str
    prix: float

    model_config = {"from_attributes": True}
