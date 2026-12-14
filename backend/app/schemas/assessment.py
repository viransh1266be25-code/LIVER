"""
HepatoCare AI Backend - Pydantic Validation Schemas
Strictly isolates 10 ML Clinical Features from Contextual Patient History.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator

class MLClinicalFeatures(BaseModel):
    """
    10 Verified Clinical Features fed exclusively to the ML Model.
    Mapped directly to the UCI ILPD training schema.
    """
    Age: float = Field(..., ge=1, le=120, description="Patient age in years")
    Gender: str = Field(..., description="Gender ('Male' or 'Female')")
    Total_Bilirubin: float = Field(..., ge=0.1, le=80.0, description="Total Bilirubin (mg/dL)")
    Direct_Bilirubin: float = Field(..., ge=0.01, le=40.0, description="Direct Bilirubin (mg/dL)")
    Alkaline_Phosphotase: float = Field(..., ge=10, le=3000, description="Alkaline Phosphatase (U/L)")
    Alamine_Aminotransferase: float = Field(..., ge=5, le=3000, description="ALT / SGPT (U/L)")
    Aspartate_Aminotransferase: float = Field(..., ge=5, le=3000, description="AST / SGOT (U/L)")
    Total_Protiens: float = Field(..., ge=1.0, le=15.0, description="Total Proteins (g/dL)")
    Albumin: float = Field(..., ge=0.5, le=8.0, description="Albumin (g/dL)")
    Albumin_and_Globulin_Ratio: float = Field(..., ge=0.1, le=5.0, description="Albumin / Globulin Ratio")

    @field_validator("Gender")
    def validate_gender(cls, v: str) -> str:
        v_title = v.strip().title()
        if v_title not in ["Male", "Female"]:
            raise ValueError("Gender must be 'Male' or 'Female'")
        return v_title

class ContextualPatientHistory(BaseModel):
    """
    Patient-reported contextual factors (symptoms, history, lifestyle).
    NOT passed into the ML model; used ONLY for medical triage guidance.
    """
    symptoms: List[str] = Field(default_factory=list, description="Self-reported symptoms (e.g. Fatigue, Jaundice)")
    medical_history: List[str] = Field(default_factory=list, description="Existing conditions (e.g. Diabetes, Fatty Liver)")
    alcohol_consumption: Optional[str] = Field(None, description="Alcohol intake history")
    emergency_flags: List[str] = Field(default_factory=list, description="Urgent symptoms (Vomiting Blood, Confusion, Severe Swelling)")

class AssessmentRequest(BaseModel):
    """Full assessment submission payload."""
    clinical_features: MLClinicalFeatures
    contextual_history: Optional[ContextualPatientHistory] = None
    consent_given: bool = Field(..., description="Explicit user informed consent toggle")

class FeatureAttribution(BaseModel):
    feature: str
    display_name: str
    value: Any
    shap_value: float
    impact_direction: str  # 'increases_risk' or 'decreases_risk'
    plain_language_explanation: str

class AssessmentResponse(BaseModel):
    assessment_id: str
    timestamp: str
    model_version: str
    experimental_score: float = Field(..., description="Raw output score (0.0 to 1.0) on ILPD distribution")
    qualified_risk_summary: str
    qualified_risk_summary_hi: Optional[str] = None
    is_emergency: bool
    emergency_warning: Optional[str] = None
    emergency_warning_hi: Optional[str] = None
    shap_explanations: List[FeatureAttribution]
    calibration_notice: str
    calibration_notice_hi: Optional[str] = None
    uncertainty_notice: str
    uncertainty_notice_hi: Optional[str] = None
    disclaimers: List[str]
    disclaimers_hi: Optional[List[str]] = None
    next_steps_guidance: List[str]
    next_steps_guidance_hi: Optional[List[str]] = None
    easy_patient_explanation: Optional[Dict[str, Any]] = None

class ExtractedLabValue(BaseModel):
    field_key: str
    label: str
    extracted_value: Optional[float]
    unit: str
    confidence: float
    is_ambiguous: bool
    normal_range: str

class LabExtractionResponse(BaseModel):
    file_name: str
    extracted_fields: List[ExtractedLabValue]
    requires_user_confirmation: bool = True
    extraction_note: str

class ChatMessageRequest(BaseModel):
    message: str
    language: Optional[str] = "en"
    report_context: Optional[Dict[str, Any]] = None
    conversation_history: Optional[List[Dict[str, str]]] = None
    api_key: Optional[str] = None
    llm_provider: Optional[str] = None

class ChatMessageResponse(BaseModel):
    reply: str
    suggested_topics: List[str]
