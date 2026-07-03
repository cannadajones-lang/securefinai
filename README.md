# SecureFinAI — API FastAPI

Plateforme IA unifiée de sécurisation des systèmes Mobile Money pour les marchés africains.

## Structure

```
securefinai/
├── main.py                  # Point d'entrée FastAPI
├── requirements.txt
├── models/
│   └── schemas.py            # Modèles Pydantic partagés
└── routers/
    ├── fraud.py               # Module 1 : Détection de fraude
    ├── kyc.py                 # Module 2 : KYC intelligent / biométrie
    ├── cybersecurity.py       # Module 3 : Cybersécurité Mobile Money
    └── responsible_ai.py      # Module 4 : IA responsable / inclusion financière
```

## Installation

```bash
pip install -r requirements.txt
```

## Lancement

```bash
uvicorn main:app --reload --port 8000
```

Documentation interactive (Swagger) : http://localhost:8000/docs

## Endpoints principaux

### Module 1 — Fraude
- `POST /fraud/analyze` : analyse une transaction et retourne un score de risque
- `GET /fraud/history/{user_id}` : historique des transactions analysées

### Module 2 — KYC / biométrie
- `POST /kyc/verify-document` : vérifie un document d'identité
- `POST /kyc/verify-biometrics` : vérifie une correspondance faciale (selfie vs référence)
- `GET /kyc/status/{user_id}` : statut KYC d'un utilisateur

### Module 3 — Cybersécurité Mobile Money
- `POST /cybersecurity/analyze-event` : analyse un événement (login, SIM swap, appel API, session USSD)
- `GET /cybersecurity/events/{user_id}` : historique des événements

### Module 4 — IA responsable
- `POST /responsible-ai/check-fairness` : vérifie l'explicabilité et détecte des signaux de biais
- `GET /responsible-ai/guidelines` : principes d'IA responsable appliqués

## Notes importantes

Cette version utilise une **logique basée sur des règles** pour chaque module (scoring de fraude,
vérification KYC, détection d'anomalies), pensée comme un squelette fonctionnel et démontrable
pour un hackathon. Pour aller plus loin :

- **Fraude** : brancher un vrai modèle ML (ex: XGBoost / Isolation Forest) entraîné sur données historiques.
- **KYC** : intégrer un moteur OCR (Tesseract, Google Vision) et un modèle de reconnaissance faciale (ArcFace, FaceNet).
- **Cybersécurité** : réutiliser ton pipeline DBSCAN + PCA du projet UEBA pour la détection d'anomalies comportementales.
- **IA responsable** : ajouter des tests statistiques de biais (ex: disparate impact ratio) sur des cohortes réelles.

Le stockage est actuellement en mémoire (dictionnaires Python) — à remplacer par une vraie base
de données (PostgreSQL, Redis pour le cache temps réel) en production.
