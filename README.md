# Application de notes collaboratives

Projet Django pour créer, partager et versionner des notes collaboratives.

## Structure
- `backend/` : projet Django principal
- `backend/base/` : page d’accueil et layout global
- `backend/users/` : gestion des utilisateurs, inscription, connexion, profil, tableau de bord
- `backend/notes/` : gestion des notes, versions, partages, commentaires, export et API
- `static/` : assets partagés (Bootstrap)
- `media/` : fichiers téléchargés et médias utilisateur

## Fonctionnalités
- authentification Django
- notes CRUD
- partage avec permissions lecture/commentaire/édition
- historique de versions et restauration
- export Markdown et PDF
- recherche de notes
- interface Bootstrap responsive
- API REST avec Django REST Framework
- WebSocket Channels pour collaboration en temps réel

## Installation
1. Activer l’environnement virtuel :

```powershell
& "C:\Users\pc\Desktop\python project\venv\Scripts\Activate.ps1"
```

2. Installer les dépendances :

```powershell
pip install -r requirements.txt
```

3. Créer la base de données MySQL `collab_notes` et configurer l’utilisateur dans `backend/backend/settings.py`.

4. Appliquer les migrations :

```powershell
cd backend
python manage.py makemigrations
python manage.py migrate
```

5. Créer un superutilisateur :

```powershell
python manage.py createsuperuser
```

6. Lancer le serveur :

```powershell
python manage.py runserver
```

7. Ouvrir `http://127.0.0.1:8000/`.

## Notes
- Le fichier `backend/backend/settings.py` utilise MySQL par défaut.
- `channels` est configuré avec une couche en mémoire pour développement.
- L’API REST est disponible sous `/notes/api/`.
