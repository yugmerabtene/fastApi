# Chapitre 20 — MongoDB

## Projet fil rouge — où en est-on ?

Le cours a utilisé SQL avec SQLAlchemy au chapitre 14. Cette partie construit une
**variante MongoDB** dans un dossier séparé pour ne pas casser l'exemple SQL :

```text
todo_app_mongo/
└── app/
    ├── database.py    ← [NOUVEAU] connexion PyMongo
    ├── schemas.py     ← [NOUVEAU] modèles Pydantic
    ├── main.py        ← [NOUVEAU] application
    └── routers/
        └── taches.py  ← [NOUVEAU] CRUD MongoDB
```

Le projet complet est assemblé au chapitre 21.

---

## Objectifs

- Démarrer une base MongoDB.
- Connecter FastAPI à MongoDB avec PyMongo.
- Manipuler des documents et des `ObjectId`.
- Exposer un CRUD dans une API.
- Filtrer, paginer et agréger les données.

---

## 1. Pourquoi MongoDB ?

MongoDB est une base de données orientée documents. Elle stocke des objets JSON
étendus (BSON) dans des collections.

| SQL | MongoDB |
|-----|---------|
| table | collection |
| ligne | document |
| colonne | champ |
| clé primaire | `_id` |
| `JOIN` | documents imbriqués ou `$lookup` |
| schéma fixe | schéma souple |

MongoDB est pertinent quand les documents varient, quand les données sont
imbriquées ou quand on veut prototyper vite. SQL reste préférable pour des
relations complexes et des contraintes fortes.

## 2. Démarrer MongoDB

### Avec Docker

```bash
docker run -d --name mongo-todo -p 27017:27017 mongo:7
```

### Avec un service local

Installer MongoDB Community Server, puis lancer le service :

```bash
sudo systemctl start mongod
```

### Avec MongoDB Atlas

Créer un cluster gratuit sur <https://www.mongodb.com/atlas>, puis récupérer une
chaîne de connexion du type :

```text
mongodb+srv://utilisateur:motdepasse@cluster.mongodb.net/
```

Ne jamais versionner un mot de passe. Utilisez une variable d'environnement.

Vérifier la connexion :

```bash
mongosh "mongodb://localhost:27017"
```

## 3. Installer PyMongo

```bash
python -m pip install pymongo
```

PyMongo est le pilote officiel synchrone. Pour un usage asynchrone, on utilise
`motor` ou la version asynchrone de PyMongo.

## 4. Se connecter

```python
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=5000)
db = client["todo_app"]
taches = db["taches"]

print(db.name)
```

**Sortie attendue**

```text
todo_app
```

`MongoClient` ne se connecte pas immédiatement : la première opération établit la
connexion. `serverSelectionTimeoutMS` évite d'attendre indéfiniment.

## 5. Documents et `ObjectId`

```python
resultat = taches.insert_one(
    {
        "titre": "Apprendre MongoDB",
        "description": "CRUD avec PyMongo",
        "terminee": False,
        "priorite": 3,
    }
)

print(resultat.inserted_id)
```

**Sortie attendue** (exemple)

```text
65f1c2a9b3d4e5f6a7b8c9d0
```

MongoDB ajoute automatiquement un champ `_id` de type `ObjectId`. Cet identifiant
n'est pas une chaîne : convertissez-le pour JSON.

```python
from bson import ObjectId

identifiant = str(resultat.inserted_id)
print(ObjectId.is_valid(identifiant))
```

**Sortie attendue**

```text
True
```

## 6. CRUD avec PyMongo

### Lire un document

```python
document = taches.find_one({"titre": "Apprendre MongoDB"})
print(document["priorite"])
```

**Sortie attendue**

```text
3
```

### Mettre à jour

```python
taches.update_one(
    {"_id": resultat.inserted_id},
    {"$set": {"terminee": True}},
)
```

`$set` modifie uniquement les champs indiqués.

### Supprimer

```python
taches.delete_one({"_id": resultat.inserted_id})
```

### Compter

```python
print(taches.count_documents({"terminee": False}))
```

## 7. Schémas Pydantic

MongoDB n'impose pas de schéma. FastAPI, si. Définissez des modèles explicites.

```python
from datetime import datetime

from pydantic import BaseModel, Field


class TacheCreate(BaseModel):
    titre: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    terminee: bool = False
    priorite: int = Field(default=1, ge=1, le=5)


class TacheRead(BaseModel):
    id: str
    titre: str
    description: str | None
    terminee: bool
    priorite: int
    creee_le: datetime
    maj_le: datetime
```

Le champ `id` est une chaîne, car `ObjectId` n'est pas serializable directement en
JSON par Pydantic.

## 8. Convertir un document

```python
def tache_depuis_document(document):
    return {
        "id": str(document["_id"]),
        "titre": document["titre"],
        "description": document.get("description"),
        "terminee": document["terminee"],
        "priorite": document["priorite"],
        "creee_le": document["creee_le"],
        "maj_le": document["maj_le"],
    }
```

Utilisez `.get` pour les champs optionnels.

## 9. Une route FastAPI

```python
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from pymongo.database import Database

from ..database import get_db
from ..schemas import TacheCreate, TacheRead

router = APIRouter(prefix="/taches", tags=["taches"])


@router.post("/", response_model=TacheRead, status_code=201)
def creer_tache(tache: TacheCreate, db: Database = Depends(get_db)):
    maintenant = datetime.now(timezone.utc)
    document = tache.model_dump()
    document["creee_le"] = maintenant
    document["maj_le"] = maintenant
    resultat = db["taches"].insert_one(document)
    document["_id"] = resultat.inserted_id
    return tache_depuis_document(document)
```

La dependency `get_db` renvoie une base MongoDB. Elle est définie dans
`database.py` et peut être remplacée dans les tests.

## 10. Filtres et pagination

```python
filtre = {}
if terminee is not None:
    filtre["terminee"] = terminee
if priorite_min is not None:
    filtre["priorite"] = {"$gte": priorite_min}

curseur = (
    db["taches"]
    .find(filtre)
    .sort("creee_le", -1)
    .skip(skip)
    .limit(limit)
)
```

- `$gte` signifie « supérieur ou égal ».
- `sort` trie, `skip` saute des documents, `limit` borne le résultat.
- Les filtres sont des dictionnaires, jamais des chaînes concaténées.

## 11. Recherche textuelle

```python
import re

motif = re.escape(q)
filtre["$or"] = [
    {"titre": {"$regex": motif, "$options": "i"}},
    {"description": {"$regex": motif, "$options": "i"}},
]
```

`re.escape` neutralise les caractères spéciaux saisis par l'utilisateur.
`$options: "i"` ignore la casse.

Pour de grosses collections, créez un index texte plutôt qu'une regex non
ancrée.

## 12. Index

```python
db["taches"].create_index("creee_le")
db["taches"].create_index([("terminee", 1), ("priorite", -1)])
```

Un index accélère les filtres et les tris. Il ralentit légèrement les écritures
et consomme de l'espace.

## 13. Agrégation

Pour des statistiques, le pipeline d'agrégation est puissant.

```python
pipeline = [
    {"$group": {"_id": "$terminee", "total": {"$sum": 1}}},
]

print(list(db["taches"].aggregate(pipeline)))
```

**Sortie attendue** (exemple)

```text
[{'_id': False, 'total': 2}, {'_id': True, 'total': 1}]
```

Pour des compteurs simples, `count_documents` suffit et reste plus lisible.

## 14. Transactions

Les transactions MongoDB exigent un ensemble de réplicas (replica set). En local,
un simple `mongod` seul ne les active pas.

```python
with client.start_session() as session:
    with session.start_transaction():
        db["taches"].insert_one({...}, session=session)
        db["journal"].insert_one({...}, session=session)
```

Pour ce projet, une seule écriture par requête suffit : pas besoin de
transaction.

## 15. Vérifier dans Swagger

1. Lancer MongoDB.
2. Lancer l'application :

```bash
cd todo_app_mongo
uvicorn app.main:app --reload
```

3. Ouvrir <http://127.0.0.1:8000/docs>.
4. Tester `POST /taches/` avec :

```json
{"titre": "Apprendre MongoDB", "priorite": 3}
```

5. Récupérer l'`id` renvoyé.
6. Tester `GET /taches/{tache_id}` avec cet identifiant.
7. Tester `GET /taches/?terminee=false`.
8. Tester `PATCH /taches/{tache_id}` avec `{"terminee": true}`.
9. Tester `GET /taches/stats`.
10. Tester `DELETE /taches/{tache_id}` puis vérifier le `404`.

## 16. Pièges

1. Utiliser un `ObjectId` comme chaîne sans conversion.
2. Exposer `_id` directement dans un modèle Pydantic.
3. Concaténer une saisie utilisateur dans une requête.
4. Oublier `serverSelectionTimeoutMS` et attendre longtemps.
5. Ne pas indexer les champs filtrés.
6. Croire que MongoDB valide le schéma : c'est le rôle de Pydantic.
7. Attendre des transactions sur un serveur standalone.

## Points clés

- MongoDB stocke des documents BSON dans des collections.
- PyMongo fournit `insert_one`, `find`, `update_one`, `delete_one`.
- `ObjectId` doit être converti en chaîne pour JSON.
- Pydantic valide les entrées même si MongoDB est souple.
- Les filtres sont des dictionnaires, avec `$gte`, `$regex`, etc.
- Les index accélèrent les requêtes.
- Swagger permet de vérifier chaque route.

## Exercices

1. Insérer trois tâches avec des priorités différentes.
2. Compter les tâches terminées.
3. Ajouter un filtre `priorite_min` à la route de liste.
4. Créer un index sur `terminee`.
5. Écrire un pipeline qui compte les tâches par priorité.
6. Vérifier le CRUD complet dans Swagger.

---

Précédent : [Déploiement](19-deploiement.md) | Suivant : [Projet : API de tâches avec MongoDB](21-projet-taches-mongodb.md)
