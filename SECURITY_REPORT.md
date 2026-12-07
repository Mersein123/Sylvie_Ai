# Rapport de sécurité — Sylvie_Ai

**Date :** 7 décembre 2026
**Conclusion : NON PRÊT POUR LE DÉPLOIEMENT**

## Mesures présentes et vérifiées

- Routes API fonctionnelles protégées par Bearer JWT; login, acceptation
  d'invitation et endpoints de santé sont publics. Les actions sensibles
  appliquent les rôles Admin/Operator/Viewer.
- Mots de passe utilisateurs hachés avec Argon2. JWT HS256 expirant après
  30 minutes; logout et changement de rôle incrémentent la version du token.
- Secrets SSH, Telnet et SNMP chiffrés avec Fernet au repos. Les valeurs
  secrètes ne sont pas incluses dans `NetworkConfig.to_dict()`.
- La clé Fernet est montée depuis `secrets/credentials_encryption_key`, fichier
  ignoré par Git. Une perte de cette clé rend les secrets chiffrés illisibles.
- Les scans exigent une IP littérale incluse dans un CIDR actif; les CIDR
  demandés doivent être inclus dans cette portée, avec une limite de
  4 096 adresses.
- L'ancienne configuration de plage d'exemple a été désactivée et conservée;
  aucune plage n'est active. Aucun scan actif n'a été exécuté.
- Les ports frontend/API ne sont publiés que sur loopback; PostgreSQL et Ollama
  restent sur les réseaux internes Compose.
- La recherche de motifs usuels de clés privées/tokens dans le code n'a rien
  détecté. Ce contrôle par motifs n'est pas une garantie d'absence de secrets.

## Vulnérabilités d'images restantes

Scans Docker Scout des images finales :

| Image | Critiques | Élevées | Autres |
|---|---:|---:|---|
| Backend | 2 | 3 | 9 moyennes, 59 faibles |
| Frontend | 0 | 0 | 2 moyennes, 1 faible |
| PostgreSQL 16.16 Alpine 3.24 | 4 | 42 | 34 moyennes, 8 faibles, 1 non spécifiée |
| Ollama 0.40.21 | 0 | 0 | 43 moyennes, 3 faibles |

Docker Scout identifie dans ChromaDB 1.5.9 deux CVE critiques
(`CVE-2026-45833`, `CVE-2026-45829`) et deux élevées
(`CVE-2026-45831`, `CVE-2026-45830`). `pip-audit` signale cinq avis connus sur
ce paquet et ne donne pas de version corrigée. L'index de paquets consulté ne
propose pas de version ChromaDB plus récente que 1.5.9.

Scout rapporte aussi `setuptools 70.3.0` dans les couches du backend, bien que
`pip show setuptools` dans le conteneur final indique que setuptools n'est pas
installé au runtime. Ce désaccord SBOM/couches reste à clarifier; il n'a pas été
ignoré ni supprimé du rapport.

L'image frontend a été reconstruite avec mise à niveau Alpine : ses constats
critiques/élevés précédents ne sont plus présents dans le scan final.
PostgreSQL a été mis à jour à 16.16, mais conserve des résultats critiques et
élevés. Aucun résultat n'a été masqué ou exclu.

## Risques et limites résiduels

1. **Bloquant :** CVE critiques ChromaDB et PostgreSQL, et avis élevés restants
   sur PostgreSQL/backend.
2. Pas de limitation de débit login, pas de MFA ni de flux de renouvellement
   des tokens. Le token est gardé dans `sessionStorage`.
3. La clé Fernet est un fichier hôte monté comme secret Compose local; Docker
   Compose ne chiffre pas lui-même ce fichier au repos. Pas de procédure de
   rotation de clé testée.
4. Les invitations retournent le token à l'interface administrateur; leur
   distribution doit se faire par un canal sécurisé. Aucun SMTP d'invitation
   n'est configuré.
5. Aucun TLS/reverse proxy, pare-feu de production, audit externe ou test
   d'intrusion n'a été réalisé. Ne pas rendre les ports publics.
6. La portée configurée ne prouve pas l'autorisation réelle du propriétaire
   d'un réseau. L'administrateur doit vérifier l'autorisation avant activation.
7. Aucun utilisateur n'existe encore en base; l'initialisation du premier
   administrateur est nécessaire avant connexion.

## Conditions bloquantes avant déploiement

- Corriger ou remplacer les dépendances/images critiques et élevées, puis
  reconstruire et rescanner toutes les images.
- Clarifier le constat `setuptools` du SBOM.
- Ajouter protection contre la force brute et établir les politiques de session,
  d'invitation et de récupération de compte.
- Gérer les secrets avec un gestionnaire adapté à la production, organiser la
  rotation et tester les sauvegardes/restaurations avec les clés.
- Mettre en place TLS, reverse proxy, règles réseau et journalisation.
- Compléter les fonctionnalités/tests réseau et faire vérifier chaque portée.
- Exécuter les tests d'intégration/E2E et restaurer réellement une sauvegarde.

**Décision : NON PRÊT POUR LE DÉPLOIEMENT.**
