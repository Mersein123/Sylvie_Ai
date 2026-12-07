# Guide d'exploitation et de déploiement — Sylvie_Ai

## Décision

**NON PRÊT POUR UN DÉPLOIEMENT DISTANT OU PUBLIC.** Les scans d'images
signalent encore des CVE critiques et élevées. L'application n'a pas de TLS,
de reverse proxy ni de contrôles anti-force-brute. Les ports restent limités à
`127.0.0.1`; ne les publiez pas sur un réseau distant.

## Lancement local vérifié

À la racine du dépôt, après avoir préparé `.env` et le fichier de clé selon
[DOCKER_GUIDE.md](DOCKER_GUIDE.md) :

```powershell
docker compose config
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f
```

Ports locaux : frontend `http://localhost:3000`, API
`http://localhost:8000`, documentation API `/docs`. Les ports hôte sont liés à
loopback. PostgreSQL et Ollama ne sont pas publiés.

Créer le premier administrateur une seule fois :

```powershell
docker compose exec backend python -m app.cli
```

Le CLI demande l'adresse e-mail puis un mot de passe d'au moins 12 caractères
avec saisie masquée. Aucun utilisateur n'existe actuellement. Après connexion,
l'administrateur doit créer des invitations, puis configurer une plage réseau
qu'il est expressément autorisé à diagnostiquer. Aucune plage n'est active à
ce jour.

## Services

| Service | Usage | Port hôte |
|---|---|---|
| `frontend` | React servi par Nginx | `127.0.0.1:3000` |
| `backend` | API FastAPI | `127.0.0.1:8000` |
| `db-init` | Initialisation/migration SQLAlchemy | Aucun |
| `postgres` | Données persistantes | Aucun |
| `ollama` | Modèles IA locaux | Aucun |

## Exploitation et persistance

```powershell
docker compose logs -f backend
docker compose restart
docker compose up -d --build
docker compose down
```

`docker compose down` conserve les volumes. Ne pas ajouter `-v` à l'arrêt
ordinaire. Les volumes incluent PostgreSQL, ChromaDB, les modèles Ollama et les
logs backend.

Avant toute migration, créer et vérifier une sauvegarde PostgreSQL; les
identifiants migrés ne sont récupérables qu'avec la clé Fernet correspondante.
Une sauvegarde pré-migration chiffrée a été créée localement; sa restauration
effective n'a pas été testée. Voir [DOCKER_GUIDE.md](DOCKER_GUIDE.md).

## Conditions avant serveur distant

1. Résoudre les CVE critiques/élevées et rescanner les images.
2. Mettre un reverse proxy TLS devant l'application et définir les règles de
   pare-feu; ne jamais publier PostgreSQL/Ollama.
3. Ajouter anti-force-brute, politique de sessions et gestion durable des
   secrets; tester rotation de clé et restauration.
4. Vérifier les rôles sur toutes les routes, les invitations et le bootstrap
   administrateur.
5. Mettre en place sauvegardes chiffrées, journaux/rétention, supervision et
   tests de reprise.
6. Compléter les capacités réseau et vérifier explicitement les autorisations
   des CIDR avant toute analyse active.
7. Exécuter les tests d'intégration, E2E, migration et sécurité sur un
   environnement isolé.

Ne déployer rien automatiquement et ne rendre aucun port public avant une
nouvelle validation.
