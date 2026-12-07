# Audit technique et fonctionnel — Sylvie_Ai

**État au 7 décembre 2026 : NON PRÊT POUR LE DÉPLOIEMENT**

## Périmètre

Revue du backend, du frontend, des fichiers Docker, des dépendances et de la
stack locale. Les tests réseau actifs ont été limités à aucun scan : aucune
cible n'a été confirmée comme autorisée. Les contrôles HTTP ont utilisé
`127.0.0.1`.

## Architecture vérifiée

| Composant | Technologie | État observé |
|---|---|---|
| Interface | React 18, Vite, Nginx non privilégié | Build réussi; pages servies par Compose |
| API | FastAPI, Python 3.11, Uvicorn (1 worker) | Healthy; API sensible protégée par Bearer JWT |
| Données | PostgreSQL 16.16 Alpine | Healthy; volume persistant; initialiseur terminé |
| Modèles IA | Ollama `0.40.21` | Healthy; aucune génération de modèle retestée |
| Recherche RAG | ChromaDB embarqué, `1.5.9` | Utilisé par le backend; CVE critiques non corrigées |

Les ports hôte de l'interface et de l'API restent liés à `127.0.0.1:3000` et
`127.0.0.1:8000`. PostgreSQL et Ollama ne publient aucun port hôte.

## Fonctionnalités et statut

| Fonctionnalité | Statut | Constats |
|---|---|---|
| Authentification et rôles | PARTIELLEMENT FONCTIONNEL | Argon2, JWT HS256 (30 min), rôles Admin/Operator/Viewer, révocation au logout; tests d'accès réussis. Aucun utilisateur n'existe encore en base. Pas de MFA ni de limitation de débit. |
| Chiffrement des secrets d'équipements | PARTIELLEMENT FONCTIONNEL | Fernet au repos, clé montée comme fichier Docker secret; sérialisation sans champs secrets testée. Rotation de clé non automatisée. |
| Périmètre des diagnostics | RÉUSSI (contrôles unitaires) | Cible IP littérale dans le CIDR actif, sous-réseau inclusif, maximum 4 096 adresses. Aucun scan réel effectué. |
| Ping, TCP, DNS, traceroute | PARTIELLEMENT FONCTIONNEL | Endpoints et validations existent; les anciens tests loopback sont documentés dans l'historique. Aucun diagnostic actif n'a été relancé dans cette validation. |
| Nmap | ÉCHOUÉ / INCOMPLET | `nmap` et `python-nmap` sont présents, mais le portscan API courant est un test TCP par socket et non un scan Nmap intégré. |
| SSH et Telnet | ÉCHOUÉ / INCOMPLET | Les champs de configuration existent et leurs secrets sont chiffrés; aucun client SSH/Telnet opérationnel n'est câblé aux routes actives. |
| Surveillance CPU, RAM, disque et bande passante | ÉCHOUÉ / ABSENT | Pas de collecte réelle de ces métriques ni de mesure de débit confirmée. |
| Analyse de journaux de sécurité/anomalies | ÉCHOUÉ / ABSENT | Pas de pipeline d'analyse centralisé identifié. |
| Historique persistant des diagnostics | ÉCHOUÉ / ABSENT | L'historique diagnostics ne dispose pas encore d'un stockage persistant. |
| Alertes et historiques | PARTIELLEMENT FONCTIONNEL | Les routes et tables existent; l'interface utilise les données API, sans faux succès de secours. La couverture fonctionnelle complète n'a pas été vérifiée. |
| Topologie réseau | PARTIELLEMENT FONCTIONNEL | Les liens sont inférés à partir du sous-réseau; ils ne démontrent pas une topologie physique. |
| Frontend | PARTIELLEMENT FONCTIONNEL | Build, racine et route `/login` répondent; interactions de toutes les pages non couvertes par des tests E2E. |
| Docker Compose et persistance PostgreSQL | RÉUSSI EN LOCAL | Build, démarrage, healthchecks et test de persistance après redémarrage réussis. Ports limités à loopback. |
| Sécurité des images | ÉCHOUÉ / BLOQUANT | Docker Scout signale des CVE critiques et élevées dans le backend et PostgreSQL; détails dans [SECURITY_REPORT.md](SECURITY_REPORT.md). |

## Base de données et portée réseau

`db-init` s'est terminé avec le code 0. Les tables d'authentification ont été
créées et les colonnes d'identifiants sont de type `TEXT`. Une configuration
historique correspondant à une plage d'exemple a été conservée mais désactivée;
il ne reste aucune plage réseau active. La vérification n'a trouvé aucune
valeur d'identifiant non chiffrée. Aucun utilisateur n'est présent : créer le
premier administrateur avant l'utilisation normale.

Le backend voit les interfaces du conteneur, pas directement celles de l'hôte
Windows. Les scans restent bloqués tant qu'un administrateur n'a pas défini et
activé une plage réellement autorisée.

## Travaux effectués

- Authentification invite-only, contrôle des rôles et révocation des tokens.
- Chiffrement Fernet des identifiants SSH/Telnet/SNMP et migration idempotente.
- Contrôle du périmètre des diagnostics et désactivation de la plage d'exemple.
- Mise à jour des dépendances frontend et des paquets système des images.
- Chargement différé des pages React; chunk d'entrée réduit à 255,72 kB minifié
  (85,82 kB gzip).
- Mise à jour des rapports et guides selon les vérifications réellement faites.

## Décision

**NON PRÊT POUR LE DÉPLOIEMENT.** Les fonctionnalités réseau demeurent
incomplètes et des CVE critiques subsistent. Voir
[TEST_REPORT.md](TEST_REPORT.md), [SECURITY_REPORT.md](SECURITY_REPORT.md),
[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) et [DOCKER_GUIDE.md](DOCKER_GUIDE.md).
