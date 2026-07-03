"""
Module 3 : Cybersécurité Mobile Money
Détection d'anomalies sur les événements (connexions, SIM swap, appels API, sessions USSD).
"""
from fastapi import APIRouter
from collections import defaultdict
from models.schemas import SecurityEventInput, SecurityAssessment, ThreatLevel

router = APIRouter(prefix="/cybersecurity", tags=["Cybersécurité Mobile Money"])

# Compteurs simplifiés en mémoire par utilisateur (remplacer par UEBA / DBSCAN en prod)
EVENT_LOG: dict = defaultdict(list)

SIM_SWAP_RISK_WINDOW_EVENTS = 5


@router.post("/analyze-event", response_model=SecurityAssessment)
def analyze_event(event: SecurityEventInput):
    anomalies = []
    threat = ThreatLevel.NONE

    key = event.user_id or event.source_ip or "unknown"
    EVENT_LOG[key].append(event.dict())

    if event.event_type == "sim_swap":
        anomalies.append("evenement_sim_swap_detecte")
        threat = ThreatLevel.HIGH

    if event.event_type == "login" and event.device_fingerprint:
        known_fingerprints = {
            e.get("device_fingerprint")
            for e in EVENT_LOG[key]
            if e.get("event_type") == "login"
        }
        if len(known_fingerprints) > 3:
            anomalies.append("multiples_appareils_utilises")
            threat = ThreatLevel.MEDIUM if threat == ThreatLevel.NONE else threat

    if event.event_type == "ussd_session" and len(EVENT_LOG[key]) > SIM_SWAP_RISK_WINDOW_EVENTS:
        anomalies.append("frequence_ussd_anormale")
        threat = ThreatLevel.MEDIUM if threat == ThreatLevel.NONE else threat

    if event.event_type == "api_call" and event.metadata and event.metadata.get("rate_per_min", 0) > 60:
        anomalies.append("beaconing_api_suspect")
        threat = ThreatLevel.HIGH

    if not anomalies:
        action = "Aucune action requise."
    elif threat == ThreatLevel.HIGH:
        action = "Verrouiller le compte et notifier l'utilisateur + équipe sécurité."
    elif threat == ThreatLevel.MEDIUM:
        action = "Demander une authentification renforcée (OTP + question de sécurité)."
    else:
        action = "Journaliser et surveiller."

    return SecurityAssessment(
        event_id=event.event_id,
        threat_level=threat,
        anomalies_detected=anomalies,
        action_required=action,
    )


@router.get("/events/{user_id}")
def get_events(user_id: str):
    return {"user_id": user_id, "events": EVENT_LOG.get(user_id, [])}
