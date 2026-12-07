# Guide Docker — Sylvie_Ai

> **Avertissement :** l'exécution locale est vérifiée; le projet n'est pas prêt
> pour Internet ou un serveur distant. Des CVE critiques/élevées restent dans
> les images. Détails : [SECURITY_REPORT.md](SECURITY_REPORT.md).

## Architecture Docker

- `frontend` : build React/Vite, servi par Nginx non privilégié.
- `backend` : FastAPI/Python 3.11, utilisateur non privilégié, capacité
  `NET_RAW` limitée pour certains diagnostics.
- `db-init` : crée les tables SQLAlchemy et chiffre les anciennes valeurs de
  credential en clair; s'arrête après réussite.
- `postgres` : PostgreSQL 16.16, volume `postgres_data`.
- `ollama` : serveur IA interne, volume `ollama_data`.
- ChromaDB est embarqué dans le backend, volume `chroma_data`; les logs sont
  dans `backend_logs`.

Les ports hôte sont strictement liés à `127.0.0.1:3000` et `127.0.0.1:8000`.
PostgreSQL (5432) et Ollama (11434) ne sont pas publiés. Docker expose au
backend les interfaces du conteneur, pas les cartes physiques de l'hôte.

## Prérequis et secrets locaux

- Docker Desktop en mode conteneurs Linux ou Docker Engine avec Compose.
- Internet pour les images et, si nécessaire, les modèles Ollama.
- Espace disque pour les images, la base et les modèles.

Copier le modèle et définir des valeurs uniques :

```powershell
Copy-Item .env.example .env
notepad .env
New-Item -ItemType Directory -Force .\secrets | Out-Null
```

Remplacer `POSTGRES_PASSWORD` et `SECRET_KEY` par des valeurs aléatoires
distinctes; `SECRET_KEY` doit avoir au moins 32 caractères. Pour éviter les
problèmes d'URL SQL, limiter le mot de passe PostgreSQL aux lettres/chiffres et
`-`, `_`, `.`.

Créer la clé Fernet locale avec le générateur cryptographique Windows :

```powershell
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$bytes = New-Object byte[] 32
$rng.GetBytes($bytes)
$key = [Convert]::ToBase64String($bytes).Replace('+', '-').Replace('/', '_')
[System.IO.File]::WriteAllText(
  (Join-Path $PWD 'secrets\credentials_encryption_key'),
  $key,
  [System.Text.Encoding]::ASCII
)
```

`.env` et `secrets/` sont ignorés par Git. Compose monte la clé dans backend et
`db-init`; le fichier hôte n'est pas chiffré par Compose. Protéger ce fichier,
en conserver une copie sécurisée séparée et ne pas le perdre : sans cette clé,
les credentials chiffrés ne peuvent pas être relus. Ne jamais réutiliser une
clé d'un autre environnement.

## Construire, démarrer et vérifier

```powershell
docker compose config
docker compose build
docker compose up -d
docker compose ps
docker compose logs -f
```

Healthchecks attendus : backend, frontend, PostgreSQL et Ollama `healthy`;
`db-init` `Exited (0)` après initialisation.

Créer le premier administrateur :

```powershell
docker compose exec backend python -m app.cli
```

Saisie du mot de passe masquée, longueur minimale 12 caractères. La commande
est désactivée dès qu'un compte existe. Ensuite, utiliser l'écran Utilisateurs
pour créer des invitations. Vérifier chaque portée réseau autorisée avant de
l'activer. L'ancienne configuration d'exemple a été conservée inactive; aucune
portée n'est active actuellement.

## Modèles Ollama

Le service Ollama est interne. Les fonctionnalités de chat nécessitent les
modèles prévus dans `.env`; téléchargement éventuel :

```powershell
docker compose exec ollama ollama pull llama3.2:3b
docker compose exec ollama ollama pull nomic-embed-text
```

Le statut healthy du service ne prouve pas que la génération ou les modèles
fonctionnent; ces scénarios ne sont pas validés dans ce rapport.

## Commandes usuelles

```powershell
docker compose ps
docker compose logs -f backend
docker compose restart
docker compose up -d --build
docker compose down
```

`docker compose down` conserve les volumes. N'utiliser `down -v` que si la
suppression définitive de toutes les données a été explicitement décidée.

## Sauvegarde et restauration PostgreSQL

Les fichiers d'archive custom-format sont binaires. Pour éviter les conversions
de texte de PowerShell, créer l'archive dans le conteneur puis la copier :

```powershell
docker compose exec -T postgres sh -c 'pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB" -f /tmp/sylvie.dump'
docker compose cp postgres:/tmp/sylvie.dump .\secrets\sylvie.dump
docker compose exec -T postgres rm /tmp/sylvie.dump
```

Conserver l'archive sur un support chiffré et limiter son accès : elle peut
contenir des données personnelles et des credentials chiffrés. Une sauvegarde
pré-migration de cette session a été chiffrée avec Fernet et vérifiée par
`pg_restore --list`; une restauration complète n'a pas été exécutée.

Pour restaurer, utiliser une base cible préparée et validée, puis copier
l'archive dans le conteneur :

```powershell
docker compose cp .\secrets\sylvie.dump postgres:/tmp/sylvie.dump
docker compose exec -T postgres sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" /tmp/sylvie.dump'
docker compose exec -T postgres rm /tmp/sylvie.dump
```

Ne pas restaurer par-dessus une base utile sans sauvegarde et plan validés.
Sauvegarder aussi les volumes ChromaDB et Ollama selon une procédure dédiée.

## Dépannage et limites

- `docker compose logs backend db-init postgres ollama` pour les erreurs de
  démarrage; ne pas copier des secrets présents dans les logs.
- Les routes API sensibles exigent un Bearer JWT; les ports loopback ne
  remplacent pas cette authentification.
- Les diagnostics actifs nécessitent un CIDR configuré et autorisé. Aucun scan
  LAN/Internet n'a été réalisé. Pas de Nmap opérationnel dans le portscan API.
- Pour l'état réel des vulnérabilités et fonctionnalités, consulter
  [TEST_REPORT.md](TEST_REPORT.md) et [AUDIT_TECHNIQUE.md](AUDIT_TECHNIQUE.md).
