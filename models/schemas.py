"""
Schémas Pydantic pour SecureFinAI
Modèles de données partagés entre les 4 modules.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ---------- MODULE 1 : Détection de fraude ----------

class TransactionInput(BaseModel):
    transaction_id: str
    user_id: str
    amount: float = Field(..., gt=0)
    currency: str = "XOF"
    sender_number: str
    receiver_number: str
    timestamp: Optional[datetime] = None
    device_id: Optional[str] = None
    location: Optional[str] = None
    transaction_type: str = Field(..., description="depot, retrait, transfert, paiement")


class FraudRiskLevel(str, Enum):
    LOW = "faible"
    MEDIUM = "moyen"
    HIGH = "eleve"
    CRITICAL = "critique"


class FraudPrediction(BaseModel):
    transaction_id: str
    risk_score: float = Field(..., ge=0, le=1)
    risk_level: FraudRiskLevel
    triggered_rules: List[str]
    recommendation: str


# ---------- MODULE 2 : KYC intelligent / biométrie ----------

class KYCDocumentInput(BaseModel):
    user_id: str
    document_type: str = Field(..., description="cni, passeport, permis")
    document_number: str
    full_name: str
    date_of_birth: str
    document_image_b64: Optional[str] = None


class BiometricVerificationInput(BaseModel):
    user_id: str
    selfie_image_b64: Optional[str] = None
    reference_image_b64: Optional[str] = None
    liveness_check: bool = True


class KYCStatus(str, Enum):
    APPROVED = "approuve"
    PENDING = "en_attente"
    REJECTED = "rejete"
    MANUAL_REVIEW = "revue_manuelle"


class KYCResult(BaseModel):
    user_id: str
    status: KYCStatus
    confidence_score: float = Field(..., ge=0, le=1)
    checks_passed: List[str]
    checks_failed: List[str]
    notes: Optional[str] = None


# ---------- MODULE 3 : Cybersécurité Mobile Money ----------

class SecurityEventInput(BaseModel):
    event_id: str
    user_id: Optional[str] = None
    source_ip: Optional[str] = None
    event_type: str = Field(..., description="login, sim_swap, api_call, ussd_session")
    device_fingerprint: Optional[str] = None
    metadata: Optional[dict] = None


class ThreatLevel(str, Enum):
    NONE = "aucune"
    LOW = "faible"
    MEDIUM = "moyen"
    HIGH = "eleve"


class SecurityAssessment(BaseModel):
    event_id: str
    threat_level: ThreatLevel
    anomalies_detected: List[str]
    action_required: str


# ---------- MODULE 4 : IA responsable / inclusion financière ----------

class FairnessCheckInput(BaseModel):
    model_name: str
    decision_id: str
    user_id: str
    decision: str = Field(..., description="ex: credit_accorde, credit_refuse")
    user_attributes: dict = Field(default_factory=dict, description="attributs demographiques anonymises")


class FairnessReport(BaseModel):
    decision_id: str
    is_explainable: bool
    explanation: str
    bias_flags: List[str]
    inclusion_score: float = Field(..., ge=0, le=1)
