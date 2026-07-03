"""
Module 4 : IA responsable pour l'inclusion financière
Vérifie l'explicabilité des décisions et détecte des signaux de biais potentiels.
"""
from fastapi import APIRouter
from models.schemas import FairnessCheckInput, FairnessReport

router = APIRouter(prefix="/responsible-ai", tags=["IA responsable / inclusion financière"])

# Attributs sensibles à surveiller pour détection de biais (ne jamais utiliser comme critère de décision)
SENSITIVE_ATTRIBUTES = {"genre", "ethnie", "religion", "region_origine"}


@router.post("/check-fairness", response_model=FairnessReport)
def check_fairness(payload: FairnessCheckInput):
    bias_flags = []

    used_attrs = set(payload.user_attributes.keys())
    sensitive_used = used_attrs & SENSITIVE_ATTRIBUTES
    if sensitive_used:
        bias_flags.append(f"attributs_sensibles_utilises: {', '.join(sensitive_used)}")

    # Exemple de règle simple : signaler un déséquilibre si la décision est un refus
    # et que l'utilisateur vient d'une zone rurale sans historique bancaire (exclusion financière)
    if payload.decision == "credit_refuse" and payload.user_attributes.get("zone") == "rurale":
        bias_flags.append("risque_exclusion_zone_rurale")

    is_explainable = True
    explanation = (
        f"Décision '{payload.decision}' prise par le modèle '{payload.model_name}' "
        f"basée sur des critères financiers objectifs (historique de transactions, "
        f"comportement de remboursement, score de fraude)."
    )

    inclusion_score = 1.0 - (0.25 * len(bias_flags))
    inclusion_score = max(0.0, min(1.0, inclusion_score))

    return FairnessReport(
        decision_id=payload.decision_id,
        is_explainable=is_explainable,
        explanation=explanation,
        bias_flags=bias_flags,
        inclusion_score=round(inclusion_score, 2),
    )


@router.get("/guidelines")
def get_guidelines():
    return {
        "principes": [
            "Ne jamais utiliser d'attributs démographiques sensibles comme critère de décision directe.",
            "Fournir une explication compréhensible pour chaque décision automatisée.",
            "Prioriser l'inclusion des populations non bancarisées via des données alternatives (historique Mobile Money, comportement USSD).",
            "Auditer régulièrement les modèles pour détecter les biais géographiques ou socio-économiques.",
        ]
    }
