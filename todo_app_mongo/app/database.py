"""Connexion MongoDB pour l'application.

Le client est créé à la première utilisation, puis réutilisé. Cela évite
d'ouvrir une connexion pendant les tests ou au moment de l'import du module.
"""

import os

from pymongo import MongoClient

# Configuration lue dans l'environnement, avec des valeurs par défaut pour le
# développement local.
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "todo_app")

# Variables globales utilisées comme cache : un seul client et une seule base
# sont partagés par toute l'application.
_client = None
_db = None


def get_client():
    """Renvoie le client MongoDB, en le créant au premier appel."""
    global _client
    if _client is None:
        # Le délai court évite de bloquer longtemps si MongoDB est arrêté.
        _client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
    return _client


def get_db():
    """Renvoie la base de données utilisée par l'API."""
    global _db
    if _db is None:
        _db = get_client()[MONGO_DB]
    return _db


def create_indexes(db):
    """Crée les index utiles aux tris et aux filtres.

    L'opération est idempotente : MongoDB ne recrée pas un index qui existe
    déjà avec la même définition.
    """
    # Tri par date de création, utilisé par la liste des tâches.
    db["taches"].create_index("creee_le")
    # Filtre sur l'état, puis tri par priorité décroissante.
    db["taches"].create_index([("terminee", 1), ("priorite", -1)])
