# 🧹 LP Nettoyage — Application Full Stack

## Architecture

```
├── backend/          # API FastAPI (Python)
├── frontend/         # Dashboard React
└── database/         # Schéma PostgreSQL
```

## 🚀 Installation Rapide

### 1. Base de données (PostgreSQL)

```bash
# Créer la base
createdb lpnettoyage

# Exécuter le schéma
psql lpnettoyage < database/init.sql
psql lpnettoyage < database/seed.sql
```

### 2. Backend (FastAPI)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copier et modifier le .env
cp .env.example .env
# Éditer .env avec vos credentials PostgreSQL

# Lancer le serveur
uvicorn main:app --reload --port 8000
```

L'API est disponible sur `http://localhost:8000`
Documentation Swagger: `http://localhost:8000/docs`

### 3. Frontend (React)

```bash
cd frontend
npm install
npm start
```

Le dashboard est disponible sur `http://localhost:3000`

**Identifiants par défaut:**
- Email: `admin@lpnettoyage.fr`
- Mot de passe: `admin123`

---

## 📁 Structure du projet

### Backend (`backend/`)
| Fichier | Description |
|---------|-------------|
| `main.py` | Point d'entrée FastAPI |
| `app/models.py` | Modèles SQLAlchemy (ORM) |
| `app/schemas.py` | Schémas Pydantic (validation) |
| `app/auth.py` | Authentification JWT |
| `app/database.py` | Connexion PostgreSQL |
| `app/routers/auth.py` | Routes login/register |
| `app/routers/devis.py` | Routes publiques (simulateur) |
| `app/routers/admin.py` | Routes admin protégées |

### Frontend (`frontend/src/`)
| Fichier | Description |
|---------|-------------|
| `App.js` | Router & layout |
| `api.js` | Client HTTP (Axios) |
| `pages/Dashboard.js` | Stats & graphiques |
| `pages/DevisList.js` | Gestion des devis |
| `pages/Planning.js` | Calendrier interventions |
| `pages/Clients.js` | Base clients |
| `pages/Settings.js` | Tarifs & équipes |
| `pages/Login.js` | Authentification |
| `components/Sidebar.js` | Navigation |
| `components/StatCard.js` | Cartes statistiques |
| `components/StatusBadge.js` | Badges de statut |

---

## 🔌 API Endpoints

### Public
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/devis/` | Créer un devis (simulateur) |

### Authentification
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/auth/login` | Connexion |
| POST | `/api/auth/register` | Inscription |

### Admin (JWT requis)
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/admin/stats` | Statistiques dashboard |
| GET | `/api/admin/devis` | Liste des devis |
| GET | `/api/admin/devis/{id}` | Détail d'un devis |
| PATCH | `/api/admin/devis/{id}` | Modifier un devis |
| DELETE | `/api/admin/devis/{id}` | Supprimer un devis |
| POST | `/api/admin/interventions` | Planifier intervention |
| GET | `/api/admin/interventions` | Liste interventions |
| GET | `/api/admin/clients` | Liste clients |
| GET | `/api/admin/tarifs` | Tarifs actuels |

---

## 🛠️ Stack Technique

| Couche | Technologie |
|--------|-------------|
| **Frontend** | React 18, React Router, Axios |
| **Backend** | FastAPI, SQLAlchemy, Pydantic |
| **Base de données** | PostgreSQL |
| **Auth** | JWT (python-jose) + bcrypt |
| **Style** | CSS inline (pas de dépendance UI) |

---

## 📝 Prochaines étapes

- [ ] Intégrer le simulateur de devis sur le site public
- [ ] Ajouter l'envoi d'emails (SendGrid/Mailgun)
- [ ] Génération de PDF devis/factures
- [ ] Notifications push pour nouveaux devis
- [ ] Stripe pour acomptes et abonnements

---

Développé avec ❤️ pour LP Services de Nettoyage
