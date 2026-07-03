"""
SecureFinAI — Plateforme IA unifiée pour la sécurisation des systèmes Mobile Money
en Afrique.

Point d'entrée FastAPI regroupant les 4 modules :
1. Détection de fraude
2. KYC intelligent / biométrie
3. Cybersécurité Mobile Money
4. IA responsable pour l'inclusion financière

Lancement :
    uvicorn main:app --reload --port 8000

Landing page :
    http://localhost:8000/

Documentation interactive :
    http://localhost:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from routers import fraud, kyc, cybersecurity, responsible_ai

app = FastAPI(
    title="SecureFinAI",
    description=(
        "Plateforme IA unifiée de sécurisation des systèmes Mobile Money "
        "pour les marchés africains."
    ),
    version="1.0.0",
)

# CORS ouvert pour la démo hackathon — à restreindre en production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(fraud.router)
app.include_router(kyc.router)
app.include_router(cybersecurity.router)
app.include_router(responsible_ai.router)


# --- Landing page (sert static/index.html sur la racine) ---
@app.get("/", tags=["Root"], include_in_schema=False)
def serve_landing():
    return FileResponse("static/index.html")


# Sert les fichiers statiques annexes (css, images, etc.) sous /static
app.mount("/static", StaticFiles(directory="static"), name="static")


# --- Ancien endpoint racine, déplacé sur /status pour éviter le conflit ---
@app.get("/status", tags=["Root"])
def status():
    return {
        "plateforme": "SecureFinAI",
        "statut": "operationnel",
        "modules": [
            "fraud",
            "kyc",
            "cybersecurity",
            "responsible-ai",
        ],
        "documentation": "/docs",
    }


@app.get("/health", tags=["Root"])
def health_check():
    return {"status": "ok"}
