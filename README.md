# Sylvie_Ai

Assistant réseau local composé d'une interface React, d'une API FastAPI, de
PostgreSQL, d'Ollama et d'un stockage RAG ChromaDB.

> **NON PRÊT POUR LE DÉPLOIEMENT DISTANT.** Les scans Docker Scout détectent
> encore des CVE critiques/élevées dans les images backend et PostgreSQL.
> Les ports restent sur `127.0.0.1`; ne les rendez pas publics.

## Architecture

- Frontend React 18/Vite servi par Nginx non privilégié.
- Backend Python 3.11/FastAPI avec authentification Bearer et rôles.
- PostgreSQL 16.16 pour les données persistantes.
- Ollama pour les modèles locaux; ChromaDB embarqué pour le RAG.
- Docker Compose démarre aussi `db-init`, un initialiseur ponctuel.

## Démarrage local avec Docker

Prérequis : Docker Desktop en mode Linux ou Docker Engine avec Compose.

```powershell
Copy-Item .env.example .env
notepad .env
New-Item -ItemType Directory -Force .\secrets | Out-Null
```

Remplacer les valeurs d'exemple par des secrets uniques dans `.env`, puis
générer `secrets/credentials_encryption_key` comme indiqué dans
[DOCKER_GUIDE.md](DOCKER_GUIDE.md). Ne commitez ni `.env` ni `secrets/`.

```powershell
docker compose config
docker compose build
docker compose up -d
docker compose ps
```

Interface : [http://localhost:3000](http://localhost:3000)

API : [http://localhost:8000](http://localhost:8000)

Documentation API : [http://localhost:8000/docs](http://localhost:8000/docs)

Les ports sont liés à `127.0.0.1`; PostgreSQL et Ollama restent internes.

Créer le premier compte administrateur après l'initialisation :

```powershell
docker compose exec backend python -m app.cli
```

À l'état vérifié, aucun utilisateur ni CIDR actif n'est présent. L'administrateur
doit configurer uniquement une plage réseau expressément autorisée. Aucun scan
actif n'a été exécuté.

## Fonctionnalités et limites

Les contrôles d'authentification, les tests de périmètre CIDR, les healthchecks
et la persistance PostgreSQL locale ont été validés. Ping/traceroute/DNS/TCP
existent, mais les diagnostics sur des équipements réels ne sont pas testés ici.
Nmap n'est pas intégré au portscan API; SSH/Telnet, mesure de bande passante,
collecte CPU/RAM/disque, analyse de journaux de sécurité et historique persistant
des diagnostics restent incomplets ou absents. Aucune donnée fictive n'est
présentée comme une mesure actuelle.

## Documentation

- [Audit technique](AUDIT_TECHNIQUE.md)
- [Rapport de tests](TEST_REPORT.md)
- [Rapport de sécurité](SECURITY_REPORT.md)
- [Guide de déploiement](DEPLOYMENT_GUIDE.md)
- [Guide Docker](DOCKER_GUIDE.md)

Pour arrêter sans supprimer les données persistantes :

```powershell
docker compose down
```
