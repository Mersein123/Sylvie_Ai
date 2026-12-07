\# 🌐 Network AI Assistant



> Assistant réseau intelligent avec LLM local pour la surveillance, le diagnostic et la gestion de réseau en temps réel.



!\[Version](https://img.shields.io/badge/version-1.0.0-orange)

!\[Python](https://img.shields.io/badge/python-3.11-blue)

!\[React](https://img.shields.io/badge/react-18-61dafb)

!\[FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)

!\[License](https://img.shields.io/badge/license-MIT-green)



\---



\## 📋 Table des matières



\- \[Fonctionnalités](#-fonctionnalités)

\- \[Architecture](#-architecture)

\- \[Prérequis](#-prérequis)

\- \[Installation](#-installation)

\- \[Configuration](#-configuration)

\- \[Utilisation](#-utilisation)

\- \[API](#-api)

\- \[Technologies](#-technologies)

\- \[Contribuer](#-contribuer)

\- \[Licence](#-licence)



\---



\## ✨ Fonctionnalités



\### 🔍 Découverte \& Monitoring

\- \*\*Découverte automatique\*\* du réseau (Scapy + Ping)

\- \*\*Surveillance en temps réel\*\* des appareils

\- \*\*Détection des pannes\*\* avec alertes automatiques

\- \*\*Historique des métriques\*\* (RTT, packet loss)

\- \*\*Topologie interactive\*\* du réseau



\### 🛠️ Diagnostics

\- \*\*Ping\*\* vers n'importe quelle cible

\- \*\*Traceroute\*\* pour analyser le chemin

\- \*\*Scan de ports\*\* (22, 80, 443, etc.)

\- \*\*DNS Lookup\*\* pour la résolution

\- \*\*SNMP\*\* pour les équipements réseau



\### 🤖 Intelligence Artificielle

\- \*\*LLM local\*\* (Ollama) pour l'assistance

\- \*\*Chat contextuel\*\* avec historique

\- \*\*Analyse automatique\*\* du réseau

\- \*\*Recommandations\*\* personnalisées

\- \*\*Diagnostic assisté\*\* par IA



\### 🔔 Alertes \& Notifications

\- \*\*Alertes automatiques\*\* (critiques, warnings)

\- \*\*Notifications email\*\* pour les critiques

\- \*\*Anti-spam\*\* avec cooldown

\- \*\*Historique des alertes\*\*

\- \*\*Résolution\*\* des alertes



\### 📊 Interface

\- \*\*Dashboard\*\* en temps réel

\- \*\*Thème\*\* Orange/Noir/Blanc

\- \*\*Responsive\*\* (mobile, tablette, desktop)

\- \*\*Graphiques\*\* interactifs

\- \*\*Recherche\*\* et filtres



\---



\## 🏗️ Architecture

NETWORK AI ASSISTANT │

├─────────────────────────────────────────────────────────────┤

│ │

│ ┌──────────────┐ ┌──────────────────────────┐ │

│ │ FRONTEND │ ◄─────► │ BACKEND │ │

│ │ React │ API │ FastAPI + Ollama │ │

│ │ Tailwind │ │ │ │

│ └──────────────┘ └──────────────────────────┘ │

│ │ │ │

│ │ ▼ │

│ │ ┌──────────────────────┐ │

│ └─────────────────►│ SERVICES │ │

│ │ - Discovery │ │

│ │ - Monitoring │ │

│ │ - Topology │ │

│ │ - Diagnostics │ │

│ │ - Notifications │ │

│ └──────────────────────┘ │

│ │ │

│ ▼ │

│ ┌──────────────────────┐ │

│ │ RÉSEAU LOCAL │ │

│ │ - Switchs │ │

│ │ - Routeurs │ │

│ │ - Serveurs │ │

│ └──────────────────────┘ │





\---



\## 📦 Prérequis



| Logiciel | Version | Description |

|----------|---------|-------------|

| \*\*Python\*\* | 3.11+ | Backend |

| \*\*Node.js\*\* | 18+ | Frontend |

| \*\*PostgreSQL\*\* | 14+ | Base de données |

| \*\*Ollama\*\* | Latest | LLM local |

| \*\*Git\*\* | Latest | Versioning |



\---



\## 🚀 Installation



\### 1. Cloner le repository



```bash

git clone https://github.com/votre-username/network-ai-assistant.git

cd network-ai-assistant



cd Backend



\# Créer l'environnement virtuel

python -m venv venv



\# Activer (Windows)

venv\\Scripts\\activate



\# Activer (Linux/Mac)

source venv/bin/activate



\# Installer les dépendances

pip install -r requirements.txt



\# Copier la configuration

copy .env.example .env



\# Modifier .env avec vos paramètres

notepad .env



cd Backend



\# Créer l'environnement virtuel

python -m venv venv



\# Activer (Windows)

venv\\Scripts\\activate



\# Activer (Linux/Mac)

source venv/bin/activate



\# Installer les dépendances

pip install -r requirements.txt



\# Copier la configuration

copy .env.example .env



\# Modifier .env avec vos paramètres

notepad .env





cd frontend



\# Installer les dépendances

npm install



\# Démarrer le serveur de développement

npm run dev



\# Créer la base PostgreSQL

psql -U postgres -c "CREATE DATABASE network\_ai;"



\# Créer les tables

cd Backend

python init\_network\_config.py



\# Démarrer Ollama

ollama serve



\# Télécharger un modèle

ollama pull llama3.2:3b





\# Database

DATABASE\_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/network\_ai

SYNC\_DATABASE\_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/network\_ai



\# Réseau

NETWORK\_CIDR=192.168.1.0/24

MONITORING\_INTERVAL=30



\# Ollama

OLLAMA\_BASE\_URL=http://localhost:11434

OLLAMA\_MODEL=llama3.2:3b



cd Backend

venv\\Scripts\\activate

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload



cd frontend

npm run dev



Accéder à l'application

Frontend : http://localhost:3000



API : http://localhost:8000



Documentation : http://localhost:8000/docs



Première utilisation

Configurer le réseau : http://localhost:3000/config



Entrer les informations : CIDR, passerelle, DNS



Tester la connexion : Cliquer sur "Tester"



Démarrer le contrôle : Cliquer sur "Démarrer"



Voir le dashboard : http://localhost:3000



📡 API

Endpoints principaux

Méthode	Endpoint	Description

GET	/health	Health check

GET	/api/v1/monitoring/status	Statut du monitoring

POST	/api/v1/monitoring/start	Démarrer monitoring

POST	/api/v1/monitoring/discover	Découvrir réseau

GET	/api/v1/monitoring/devices	Liste des appareils

GET	/api/v1/monitoring/alerts	Liste des alertes

POST	/api/v1/diagnostics/ping	Ping

POST	/api/v1/diagnostics/traceroute	Traceroute

POST	/api/v1/chat/	Chat avec LLM

GET	/api/v1/chat-history/sessions	Historique chat

POST	/api/v1/config/	Configuration réseau

POST	/api/v1/config/start	Démarrer contrôle

GET	/api/v1/topology/discover	Découvrir topologie





Technologies

Backend

FastAPI - Framework web



SQLAlchemy - ORM



PostgreSQL - Base de données



Ollama - LLM local



Scapy - Manipulation réseau



Ping3 - Ping Python



Netifaces - Interfaces réseau



Pydantic - Validation



Frontend

React 18 - UI



Vite - Build tool



Tailwind CSS - Styles



React Router - Navigation



Axios - HTTP client



Lucide React - Icônes



Recharts - Graphiques



DevOps

Docker - Conteneurisation



Docker Compose - Orchestration



Git - Versioning



🤝 Contribuer

Fork le projet



Créer une branche (git checkout -b feature/AmazingFeature)



Commit (git commit -m 'Add some AmazingFeature')



Push (git push origin feature/AmazingFeature)



Ouvrir une Pull Request



📄 Licence

Ce projet est sous licence MIT. Voir le fichier LICENSE pour plus de détails.



👥 Auteurs

Votre Nom - Travail initial - Votre GitHub



🙏 Remerciements

FastAPI



React



Tailwind CSS



Ollama



Scapy



📞 Support

Email : support@example.com



Issues : GitHub Issues



Documentation : Wiki



⭐ N'oubliez pas de mettre une étoile si ce projet vous aide ! ⭐



text



\---



\## 🔧 \*\*ÉTAPE 4 : Initialiser Git\*\*



```cmd

cd D:\\Mbungu



\# Initialiser Git

git init



\# Configurer Git (si pas déjà fait)

git config --global user.name "Votre Nom"

git config --global user.email "votre-email@example.com"



\# Vérifier la configuration

git config --list

🔧 ÉTAPE 5 : Ajouter les fichiers

cmd

cd D:\\Mbungu



\# Voir le statut

git status



\# Ajouter tous les fichiers (sauf ceux dans .gitignore)

git add .



\# Vérifier ce qui sera commité

git status

🔧 ÉTAPE 6 : Premier commit

cmd

git commit -m "🎉 Initial commit: Network AI Assistant v1.0.0



\- Backend FastAPI avec monitoring réseau

\- Frontend React avec Tailwind CSS

\- Découverte automatique du réseau

\- Surveillance en temps réel

\- Chat avec LLM local (Ollama)

\- Notifications email pour alertes critiques

\- Topologie interactive

\- Historique des métriques et conversations"

🔧 ÉTAPE 7 : Créer le repository GitHub

Option 1 : Via l'interface web

Allez sur https://github.com/new



Nom : network-ai-assistant





