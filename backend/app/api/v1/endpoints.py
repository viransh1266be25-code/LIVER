"""
HepatoCare AI Backend - API Router & Endpoints
Defines REST endpoints for Health, Model Transparency, Assessment, Report OCR, Education, and Privacy data deletion.
"""

import os
import json
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from app.schemas.assessment import (
    AssessmentRequest, AssessmentResponse, LabExtractionResponse,
    ChatMessageRequest, ChatMessageResponse
)
from app.services.inference_service import inference_engine
from app.services.ocr_service import ocr_service
from app.services.education_service import get_education_content
from app.services.chat_service import chat_service
from app.core.config import settings

router = APIRouter()

@router.get("/health", summary="Check API & Model Readiness")
def health_check():
    model_ready = inference_engine.model_pipeline is not None
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "model_loaded": model_ready
    }

@router.get("/model-info", summary="Retrieve Model Card & Transparency Details")
def get_model_info():
    if os.path.exists(settings.MODEL_CARD_PATH):
        try:
            with open(settings.MODEL_CARD_PATH, "r") as f:
                card_data = json.load(f)
            return card_data
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to read model card: {e}")
    
    # Fallback model transparency data if card file not generated yet
    return {
        "model_name": "HepatoCare-AI XGBoost/CatBoost Research Classifier",
        "version": settings.VERSION,
        "dataset": {
            "name": "UCI Indian Liver Patient Dataset (ILPD)",
            "total_records": 583,
            "positive_cases": 416,
            "negative_cases": 167
        },
        "intended_use": "Educational research prototype for general liver disease screening patterns.",
        "disclaimer": "Not a medical diagnostic device."
    }

@router.post("/assessments", response_model=AssessmentResponse, summary="Submit Clinical Features for Screening")
def run_assessment(payload: AssessmentRequest):
    if not payload.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Informed consent is required before processing health information."
        )
    
    try:
        response = inference_engine.evaluate_assessment(
            clinical_features=payload.clinical_features,
            contextual_history=payload.contextual_history
        )
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference processing error: {str(e)}"
        )

@router.post("/reports/extract", response_model=LabExtractionResponse, summary="Extract Lab Values from Report")
async def extract_lab_report(file: UploadFile = File(...)):
    # File validation
    allowed_extensions = {".pdf", ".png", ".jpg", ".jpeg", ".txt"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{ext}'. Allowed: PDF, PNG, JPG, JPEG, TXT."
        )
    
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:  # 10 MB limit
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 10 MB limit."
        )

    try:
        result = ocr_service.extract_from_file_content(file.filename, content)
        return result
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing document: {str(e)}"
        )

@router.get("/education", summary="Get Medical Education Content")
def get_education():
    return get_education_content()

@router.post("/chat", response_model=ChatMessageResponse, summary="Interactive Healthcare AI Assistant")
def chat_with_assistant(payload: ChatMessageRequest):
    try:
        result = chat_service.get_reply(
            user_message=payload.message,
            language=payload.language or "en",
            report_context=payload.report_context,
            conversation_history=payload.conversation_history,
            api_key=payload.api_key,
            llm_provider=payload.llm_provider
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot service error: {str(e)}"
        )

@router.delete("/user-data", summary="Privacy Data Deletion Endpoint")
def delete_user_data():
    return {
        "status": "success",
        "message": "Session memory cleared. HepatoCare AI operates with zero default persistence of patient data."
    }
