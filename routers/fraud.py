"""
Module 1 : Détection de fraude
Logique de scoring basée sur des règles (remplaçable par un vrai modèle ML entraîné).
"""
from fastapi import APIRouter
from datetime import datetime
from models.schemas import TransactionInput, FraudPrediction, FraudRiskLevel

router = APIRouter(prefix="/fraud", tags=["Détection de fraude"])

# Historique simplifié en mémoire (à remplacer par une vraie base / cache Redis)
TRANSACTION_HISTORY: dict = {}

# Seuils configurables
AMOUNT_THRESHOLD_HIGH = 500_000
VELOCITY_WINDOW_MINUTES = 10
VELOCITY_MAX_COUNT = 3


def _get_user_recent_transactions(user_id: str, now: datetime) -> list:
    history = TRANSACTION_HISTORY.get(user_id, [])
    return [
        t for t in history
        if (now - t["timestamp"]).total_seconds() <= VELOCITY_WINDOW_MINUTES * 60
    ]


@router.post("/analyze", response_model=FraudPrediction)
def analyze_transaction(tx: TransactionInput):
    now = tx.timestamp or datetime.utcnow()
    triggered_rules = []
    score = 0.0

    # Règle 1 : montant élevé
    if tx.amount >= AMOUNT_THRESHOLD_HIGH:
        triggered_rules.append("montant_eleve")
        score += 0.35

    # Règle 2 : vélocité (trop de transactions en peu de temps)
    recent = _get_user_recent_transactions(tx.user_id, now)
    if len(recent) >= VELOCITY_MAX_COUNT:
        triggered_rules.append("velocite_anormale")
        score += 0.3

    # Règle 3 : numéro émetteur == récepteur (auto-transfert suspect)
    if tx.sender_number == tx.receiver_number:
        triggered_rules.append("auto_transfert")
        score += 0.4

    # Règle 4 : changement d'appareil non reconnu
    known_devices = {t.get("device_id") for t in TRANSACTION_HISTORY.get(tx.user_id, [])}
    if tx.device_id and known_devices and tx.device_id not in known_devices:
        triggered_rules.append("nouvel_appareil")
        score += 0.2

    score = min(score, 1.0)

    if score >= 0.75:
        level = FraudRiskLevel.CRITICAL
        recommendation = "Bloquer la transaction et déclencher une vérification manuelle immédiate."
    elif score >= 0.5:
        level = FraudRiskLevel.HIGH
        recommendation = "Suspendre la transaction en attente de confirmation OTP."
    elif score >= 0.25:
        level = FraudRiskLevel.MEDIUM
        recommendation = "Autoriser mais surveiller le compte de près."
    else:
        level = FraudRiskLevel.LOW
        recommendation = "Autoriser la transaction."

    # Mise à jour de l'historique
    TRANSACTION_HISTORY.setdefault(tx.user_id, []).append({
        "timestamp": now,
        "amount": tx.amount,
        "device_id": tx.device_id,
    })

    return FraudPrediction(
        transaction_id=tx.transaction_id,
        risk_score=round(score, 2),
        risk_level=level,
        triggered_rules=triggered_rules,
        recommendation=recommendation,
    )


@router.get("/history/{user_id}")
def get_user_history(user_id: str):
    return {"user_id": user_id, "transactions": TRANSACTION_HISTORY.get(user_id, [])}
