"""Connexion SQLAlchemy pour l'exemple de tâches SQL.

Ce fichier appartient au harnais de tests du cours : la base SQLite est
recréée à chaque import pour que les exemples repartent d'un état propre.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DB_PATH = os.path.join(os.path.dirname(__file__), "todo_sql.db")
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

# SQLite suffit pour l'exemple ; check_same_thread=False permet à FastAPI
# d'utiliser la connexion depuis ses threads de travail.
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    """Fournit une session SQLAlchemy et la ferme après la requête."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
