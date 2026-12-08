"""Modèles SQLAlchemy de l'exemple de tâches SQL."""

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Classe de base des modèles SQLAlchemy."""

    pass


class ItemDB(Base):
    """Table "items" : un identifiant, un nom et un prix."""

    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(index=True)
    prix: Mapped[float]
