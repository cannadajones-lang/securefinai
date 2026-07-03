"""
Module 2 : KYC intelligent / biométrie
Vérification de documents et de correspondance biométrique (logique simulée pour démo).
"""
import re
from fastapi import APIRouter
from models.schemas import (
    KYCDocumentInput,
    BiometricVerificationInput,
    KYCResult,
    KYCStatus,
)

router = APIRouter(prefix="/kyc", tags=["KYC intelligent / biométrie"])

KYC_STORE: dict = {}


@router.post("/verify-document", response_model=KYCResult)
def verify_document(doc: KYCDocumentInput):
    checks_passed = []
    checks_failed = []

    # Vérification format numéro de document (exemple simplifié)
    if re.match(r"^[A-Z0-9]{6,15}$", doc.document_number.upper()):
        checks_passed.append("format_numero_document_valide")
    else:
        checks_failed.append("format_numero_document_invalide")

    # Vérification nom complet non vide et cohérent
    if len(doc.full_name.strip().split()) >= 2:
        checks_passed.append("nom_complet_coherent")
    else:
        checks_failed.append("nom_incomplet")

    # Vérification date de naissance plausible
    if re.match(r"^\d{4}-\d{2}-\d{2}$", doc.date_of_birth):
        checks_passed.append("date_naissance_format_valide")
    else:
        checks_failed.append("date_naissance_format_invalide")

    confidence = len(checks_passed) / (len(checks_passed) + len(checks_failed))

    if confidence == 1.0:
        status = KYCStatus.APPROVED
    elif confidence >= 0.66:
        status = KYCStatus.MANUAL_REVIEW
    else:
        status = KYCStatus.REJECTED

    result = KYCResult(
        user_id=doc.user_id,
        status=status,
        confidence_score=round(confidence, 2),
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        notes="Vérification automatique du document uniquement (OCR à intégrer).",
    )
    KYC_STORE[doc.user_id] = result.dict()
    return result


@router.post("/verify-biometrics", response_model=KYCResult)
def verify_biometrics(bio: BiometricVerificationInput):
    checks_passed = []
    checks_failed = []

    # Simulation : en prod, appeler un service de face-matching + liveness detection
    if bio.selfie_image_b64 and bio.reference_image_b64:
        checks_passed.append("images_recues")
        # Placeholder : similarité simulée (à remplacer par un vrai modèle, ex: ArcFace/FaceNet)
        similarity_score = 0.91
        if similarity_score >= 0.85:
            checks_passed.append("correspondance_faciale")
        else:
            checks_failed.append("correspondance_faciale_insuffisante")
    else:
        checks_failed.append("images_manquantes")
        similarity_score = 0.0

    if bio.liveness_check:
        checks_passed.append("liveness_detectee")
    else:
        checks_failed.append("liveness_non_verifiee")

    confidence = similarity_score if similarity_score else 0.0

    if confidence >= 0.85 and bio.liveness_check:
        status = KYCStatus.APPROVED
    elif confidence >= 0.5:
        status = KYCStatus.MANUAL_REVIEW
    else:
        status = KYCStatus.REJECTED

    return KYCResult(
        user_id=bio.user_id,
        status=status,
        confidence_score=round(confidence, 2),
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        notes="Score de similarité simulé — intégrer un vrai modèle de reconnaissance faciale en production.",
    )


@router.get("/status/{user_id}")
def get_kyc_status(user_id: str):
    return KYC_STORE.get(user_id, {"user_id": user_id, "status": "aucun_dossier"})
