# Guide — VSCode et Swagger UI

Ce guide accompagne tout le cours FastAPI. Il montre comment préparer
l'environnement, lancer une application et vérifier chaque route directement dans
le navigateur avec **Swagger UI**, sans installer d'outil externe.

## Objectifs

- Installer Python et VSCode.
- Créer un environnement virtuel et installer FastAPI.
- Lancer le serveur de développement.
- Tester les routes dans Swagger UI.
- Lire les codes HTTP, les corps JSON et les schémas.
- Diagnostiquer les erreurs courantes.

## 1. Installer Python

FastAPI fonctionne avec Python 3.8 et plus. Le cours est vérifié avec Python
3.12.

- Télécharger Python depuis <https://www.python.org/downloads/>.
- Sous Windows, cocher **Add Python to PATH** pendant l'installation.

Vérifier dans un terminal :

```bash
python3 --version
```

Sous Windows :

```bat
python --version
```

## 2. Installer VSCode

- Télécharger VSCode depuis <https://code.visualstudio.com/>.
- Installer l'extension **Python** de Microsoft.
- Facultatif : l'extension **Pylance** pour l'autocomplétion et le typage.

## 3. Ouvrir le dossier du projet

1. `Fichier > Ouvrir le dossier`.
2. Choisir le dossier qui contiendra `main.py`.
3. Ouvrir le terminal intégré avec `Ctrl+`` ` (Ctrl + accent grave).

Le terminal s'ouvre dans le dossier du projet.

## 4. Créer un environnement virtuel

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Sous Windows PowerShell :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Sous Windows `cmd` :

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

Vérifier l'interpréteur :

```bash
python -c "import sys; print(sys.executable)"
```

Le chemin doit pointer vers `.venv`.

Dans VSCode, sélectionner l'interpréteur :

1. `Ctrl+Shift+P`.
2. `Python: Select Interpreter`.
3. Choisir celui de `.venv`.

## 5. Installer FastAPI

```bash
python -m pip install "fastapi[standard]"
```

Cette installation inclut FastAPI, Uvicorn et la commande `fastapi`.

Vérifier :

```bash
python -c "import fastapi; print(fastapi.__version__)"
```

## 6. Créer une première application

`main.py` :

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def racine():
    return {"message": "Bonjour"}
```

## 7. Lancer le serveur

Depuis le dossier contenant `main.py` :

```bash
fastapi dev main.py
```

Sortie attendue :

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

Autre méthode :

```bash
uvicorn main:app --reload
```

- `main` est le module `main.py`.
- `app` est l'objet `FastAPI`.
- `--reload` relance le serveur à chaque modification.

Laisser le serveur tourner pendant les tests. `Ctrl+C` l'arrête.

## 8. Ouvrir Swagger UI

FastAPI génère automatiquement une documentation interactive :

- Swagger UI : <http://127.0.0.1:8000/docs>
- ReDoc : <http://127.0.0.1:8000/redoc>
- Schéma OpenAPI brut : <http://127.0.0.1:8000/openapi.json>

Swagger UI est l'outil utilisé dans ce cours pour vérifier les routes. Il est
toujours synchronisé avec le code : aucune collection à maintenir.

## 9. Vérifier une route GET

1. Ouvrir <http://127.0.0.1:8000/docs>.
2. Déplier `GET /`.
3. Cliquer sur **Try it out**.
4. Cliquer sur **Execute**.
5. Lire la réponse.

Résultat attendu :

```text
Code : 200
Corps : {"message":"Bonjour"}
```

## 10. Vérifier une route avec paramètre

Pour une route `GET /items/{item_id}` :

1. Déplier la route.
2. **Try it out**.
3. Saisir `42` dans le champ `item_id`.
4. **Execute**.

La réponse affiche `200` et le JSON correspondant. Le champ `item_id` est typé :
si vous saisissez `abc` alors que le type attendu est `int`, Swagger renvoie
`422`.

## 11. Vérifier une route POST

1. Déplier `POST /items/`.
2. **Try it out**.
3. Remplacer le corps d'exemple par un JSON valide :

```json
{
  "nom": "Clavier",
  "prix": 49.9
}
```

4. **Execute**.

Swagger affiche :

- l'URL appelée ;
- le corps envoyé ;
- le code HTTP (`201`, `200`, `422`...) ;
- le corps de la réponse ;
- les en-têtes ;
- la commande `curl` équivalente.

### Envoyer un fichier depuis Swagger

Quand une route accepte un fichier (`File` ou `UploadFile`), Swagger affiche un
champ de type fichier.

1. Déplier la route, par exemple `POST /uploadfile/`.
2. Cliquer sur **Try it out**.
3. Dans le champ `file`, cliquer sur **Choose file** (ou **Choisir un fichier**
   selon la langue du navigateur).
4. Sélectionner un fichier préparé à l'avance. Par exemple, créer `a.txt` avec
   le contenu `hello`, puis le choisir dans la boîte de dialogue.
5. Cliquer sur **Execute**.
6. Vérifier le code `200` et le corps JSON dans la section **Response**.

Swagger envoie automatiquement la requête en `multipart/form-data`. Il ne faut
pas saisir de JSON et il ne faut pas ajouter l'en-tête `Content-Type` à la main.

Pour une route qui accepte plusieurs fichiers, cliquer sur **Add item** (ou
**Ajouter un élément**) avant de choisir chaque fichier.

## 12. Lire les codes HTTP

| Code | Sens |
|------|------|
| `200` | succès |
| `201` | ressource créée |
| `204` | succès sans contenu |
| `400` | requête invalide |
| `401` | authentification requise |
| `403` | accès refusé |
| `404` | ressource introuvable |
| `422` | validation échouée |
| `500` | erreur serveur |

Pour une validation, le corps `422` contient le détail des champs invalides.

## 13. Authentification dans Swagger

Quand une route utilise OAuth2, un bouton **Authorize** apparaît en haut de la
page.

1. Cliquer sur **Authorize**.
2. Saisir les identifiants ou le token.
3. Valider.
4. Les requêtes suivantes incluent automatiquement l'en-tête d'authentification.

Pour un token Bearer, Swagger propose un champ `Value` : saisir le token sans le
mot `Bearer`, Swagger ajoute le préfixe.

## 14. Swagger et Postman

Swagger UI suffit pour ce cours :

- aucun logiciel à installer ;
- documentation générée depuis le code ;
- test des paramètres, corps et en-têtes ;
- visualisation des schémas et des codes.

Postman reste utile pour des collections partagées, des tests automatisés
complexes et des environnements multiples. Ces besoins ne sont pas nécessaires
ici.

## 15. Vérifier sans navigateur

`curl` permet de reproduire un appel :

```bash
curl http://127.0.0.1:8000/
```

```bash
curl -X POST http://127.0.0.1:8000/items/ \
  -H "Content-Type: application/json" \
  -d '{"nom":"Clavier","prix":49.9}'
```

Swagger affiche justement la commande `curl` correspondante, ce qui permet de la
réutiliser dans un script.

## 16. Erreurs courantes

| Symptôme | Cause probable | Solution |
|----------|----------------|----------|
| `Address already in use` | port 8000 occupé | arrêter l'autre serveur ou utiliser `--port 8001` |
| `/docs` inaccessible | serveur arrêté ou mauvaise URL | relancer, vérifier le port |
| `404` | route inexistante ou mauvais préfixe | vérifier le décorateur et le chemin |
| `422` | corps ou paramètre invalide | lire le détail, corriger le type |
| `500` | exception dans le code | lire la trace dans le terminal |
| modification non prise en compte | serveur sans `--reload` | relancer ou utiliser `fastapi dev` |
| `ModuleNotFoundError` | mauvais dossier ou mauvais module | lancer depuis le dossier contenant `main.py` |

## 17. Exercice

1. Créer `main.py` avec les routes `GET /` et `GET /items/{item_id}`.
2. Lancer `fastapi dev main.py`.
3. Ouvrir `/docs`.
4. Tester `GET /` puis `GET /items/42`.
5. Provoquer un `422` avec `GET /items/abc`.
6. Lire le schéma OpenAPI dans `/openapi.json`.

## Points clés

- Un environnement virtuel isole les dépendances du projet.
- `fastapi dev main.py` lance le serveur avec rechargement.
- Swagger UI est disponible sur `/docs`.
- **Try it out** permet d'envoyer de vraies requêtes.
- Pour un fichier, cliquer sur **Choose file** après **Try it out**, puis sur
  **Execute**.
- Les codes `200`, `201`, `204`, `404` et `422` couvrent la majorité des cas.
- Le bouton **Authorize** gère l'authentification.
- Swagger reste synchronisé avec le code, sans collection externe.

Pour l'installation détaillée de Python et de VSCode, le
[guide du cours Python](https://github.com/yugmerabtene/python/blob/main/00-guide-vscode.md) complète ce document.
