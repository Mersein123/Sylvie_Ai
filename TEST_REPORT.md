# Rapport de tests — Sylvie_Ai

**Date :** 7 décembre 2026

## Résultats

| Vérification | Résultat |
|---|---|
| `pytest -q` | **12 réussis**, 7 avertissements de dépréciation/scope asyncio |
| Compilation Python (`compileall`) | Réussie |
| Build Vite | Réussi; entrée 255,72 kB minifiée (85,82 kB gzip), Topology 208,86 kB |
| `npm audit` | 0 vulnérabilité |
| `pip-audit -r requirements.txt` | Échec attendu : 5 avis connus sur ChromaDB 1.5.9, aucun correctif publié indiqué |
| `pip check` dans l'image Docker propre | Aucune dépendance cassée |
| `docker compose config --quiet` | Réussi |
| Build et démarrage Compose | Réussis après correction de la dépendance Jinja2 manquante |
| Healthchecks backend/frontend/PostgreSQL/Ollama | Tous healthy |
| `GET /health`, `/`, `/login` | HTTP 200 |
| Endpoint API protégé sans token | HTTP 401 attendu |
| Tests auth | Login, permission Viewer refusée (403), invitation à usage unique et révocation logout couverts |
| Secrets d'équipement | Chiffrement/déchiffrement et absence de champs secrets en sérialisation testés |
| Migration `db-init` | Code de sortie 0; tables auth créées; colonnes credentials en `TEXT` |
| Données en clair en base | Aucune valeur de credential non chiffrée trouvée |
| Persistance PostgreSQL | Ligne témoin temporaire présente après redémarrage du conteneur; table témoin supprimée ensuite |
| Sauvegarde pré-migration | Archive PostgreSQL custom-format chiffrée avec Fernet; `pg_restore --list` valide; restauration réelle non testée |
| Ports hôte | Interface `127.0.0.1:3000`, API `127.0.0.1:8000`; DB/Ollama internes |

Le `pip check` de l'environnement virtuel Windows préexistant a signalé des
incompatibilités de paquets orphelins (dont `langgraph` et
`sentence-transformers`) qui ne figurent plus dans les dépendances runtime.
L'image Docker propre passe `pip check`; l'environnement virtuel local n'a pas
été purgé.

## Docker Scout — images finales

| Image | Total détecté | Critiques | Élevées | Moyennes | Faibles | Non spécifiées |
|---|---:|---:|---:|---:|---:|---:|
| Backend | 73 | 2 | 3 | 9 | 59 | 0 |
| Frontend | 3 | 0 | 0 | 2 | 1 | 0 |
| PostgreSQL 16.16 Alpine 3.24 | 89 | 4 | 42 | 34 | 8 | 1 |
| Ollama 0.40.21 | 46 | 0 | 0 | 43 | 3 | 0 |

Ces résultats sont des blocages de sécurité, pas des tests réussis. Les
constats ChromaDB sont détaillés dans [SECURITY_REPORT.md](SECURITY_REPORT.md).
Docker Scout a écrit les rapports, avec des avertissements Windows de nettoyage
de ses archives temporaires.

## Tests non exécutés

- Aucun scan Nmap, LAN, Internet ou autre cible active; aucune autorisation de
  cible n'a été fournie.
- Ping, traceroute, TCP, SSH et Telnet sur des équipements réels non retestés.
- Aucun test E2E navigateur sur formulaires/boutons, aucun test de charge.
- Aucun test de restauration effective du dump ni de rotation de clé Fernet.
- Aucun test de génération de réponse Ollama, d'envoi SMTP ou de sauvegarde
  Chroma/Ollama.
- Le bootstrap interactif du premier administrateur n'a pas été exécuté.
- Pas de migration Alembic versionnée dans le dépôt; la restauration après
  déploiement d'une évolution de schéma n'est pas couverte.

**Conclusion des tests :** exécution locale Docker vérifiée; conformité sécurité
et déploiement distant non validés.
