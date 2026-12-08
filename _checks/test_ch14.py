import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

DB_FILE = os.path.join(os.path.dirname(__file__), "test_ch14.db")
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_FILE}"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class ItemDB(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(index=True)
    prix: Mapped[float]


class ItemCreate(BaseModel):
    nom: str
    prix: float


class ItemRead(BaseModel):
    id: int
    nom: str
    prix: float
    model_config = {"from_attributes": True}


Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/items/", response_model=ItemRead, status_code=201)
def creer_item(item: ItemCreate, db: Session = Depends(get_db)):
    obj = ItemDB(nom=item.nom, prix=item.prix)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@app.get("/items/", response_model=list[ItemRead])
def lister_items(db: Session = Depends(get_db)):
    return db.scalars(select(ItemDB)).all()


@app.get("/items/{item_id}", response_model=ItemRead)
def lire_item(item_id: int, db: Session = Depends(get_db)):
    obj = db.get(ItemDB, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item introuvable")
    return obj


def test_ch14():
    client = TestClient(app)

    r = client.post("/items/", json={"nom": "Clavier", "prix": 49.9})
    assert r.status_code == 201, r.text
    created = r.json()
    assert created["id"] >= 1
    item_id = created["id"]

    r = client.get("/items/")
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.get(f"/items/{item_id}")
    assert r.status_code == 200
    assert r.json()["nom"] == "Clavier"

    assert client.get("/items/999").status_code == 404

    print("ch14 OK")
