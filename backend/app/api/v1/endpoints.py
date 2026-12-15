
"""
HepatoCare AI Backend - API Router & Endpoints

Defines REST endpoints for:
1. Health Check
2. Model Transparency
3. Liver Disease Risk Assessment
4. Lab Report OCR
5. Medical Education
6. AI Healthcare Assistant
7. Privacy and Data Deletion
"""

import os
import json

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    status,
)

from app.schemas.assessment import (
    AssessmentRequest,
    AssessmentResponse,
    LabExtractionResponse,
    ChatMessageRequest,
    ChatMessageResponse,
)

from app.services.inference_service import inference_engine
from app.services.ocr_service import ocr_service
from app.services.education_service import get_education_content
from app.services.chat_service import chat_service

from app.core.config import settings


router = APIRouter()


# ============================================================
# 1. HEALTH CHECK
# ============================================================

@router.get(
    "/health",
    summary="Check API and Model Readiness",
    tags=["Health"],
)
def health_check():

    model_ready = inference_engine.model_pipeline is not None

    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "model_loaded": model_ready,
    }


# ============================================================
# 2. MODEL INFORMATION
# ============================================================

@router.get(
    "/model-info",
    summary="Retrieve Model Card and Transparency Details",
    tags=["Model Transparency"],
)
def get_model_info():

    model_card_path = settings.MODEL_CARD_PATH

    if model_card_path.exists():

        try:
            with open(model_card_path, "r", encoding="utf-8") as file:
                card_data = json.load(file)

            return card_data

        except (OSError, json.JSONDecodeError) as error:

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to read model transparency information.",
            ) from error

    # Fallback transparency information
    return {
        "model_name": "HepatoCare AI Research Classifier",
        "version": settings.VERSION,
        "dataset": {
            "name": "UCI Indian Liver Patient Dataset (ILPD)",
            "total_records": 583,
            "positive_cases": 416,
            "negative_cases": 167,
        },
        "intended_use": (
            "Educational research prototype for general "
            "liver disease screening patterns."
        ),
        "disclaimer": (
            "This model is not a medical diagnostic device. "
            "It must not replace professional medical advice."
        ),
    }


# ============================================================
# 3. LIVER DISEASE RISK ASSESSMENT
# ============================================================

@router.post(
    "/assessments",
    response_model=AssessmentResponse,
    summary="Submit Clinical Features for Screening",
    tags=["Assessment"],
)
def run_assessment(payload: AssessmentRequest):

    if not payload.consent_given:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Informed consent is required before processing health information.",
        )

    try:

        response = inference_engine.evaluate_assessment(
            clinical_features=payload.clinical_features,
            contextual_history=payload.contextual_history,
        )

        return response

    except Exception as error:

        # Log the exception securely on the server.
        # Do not expose internal model or patient details to clients.

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing the assessment.",
        ) from error


# ============================================================
# 4. LAB REPORT OCR EXTRACTION
# ============================================================

@router.post(
    "/reports/extract",
    response_model=LabExtractionResponse,
    summary="Extract Lab Values from Report",
    tags=["Report OCR"],
)
async def extract_lab_report(file: UploadFile = File(...)):

    # Allowed file extensions
    allowed_extensions = {
        ".pdf",
        ".png",
        ".jpg",
        ".jpeg",
        ".txt",
    }

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    CHUNK_SIZE = 1024 * 1024  # 1 MB

    # Validate filename
    if not file.filename:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    # Validate extension
    ext = os.path.splitext(file.filename)[1].lower()

    if ext not in allowed_extensions:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Allowed: PDF, PNG, JPG, JPEG, TXT.",
        )

    # Read file in chunks to prevent loading oversized files into memory.
    content = bytearray()

    try:

        while True:

            chunk = await file.read(CHUNK_SIZE)

            if not chunk:
                break

            content.extend(chunk)

            if len(content) > MAX_FILE_SIZE:

                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="File size exceeds the 10 MB limit.",
                )

        if not content:

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )

        # Process the uploaded report
        result = ocr_service.extract_from_file_content(
            file.filename,
            bytes(content),
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while analyzing the uploaded document.",
        ) from error

    finally:

        await file.close()


# ============================================================
# 5. MEDICAL EDUCATION
# ============================================================

@router.get(
    "/education",
    summary="Get Medical Education Content",
    tags=["Education"],
)
def get_education():

    return get_education_content()


# ============================================================
# 6. AI HEALTHCARE CHAT ASSISTANT
# ============================================================

@router.post(
    "/chat",
    response_model=ChatMessageResponse,
    summary="Interactive Healthcare AI Assistant",
    tags=["AI Assistant"],
)
def chat_with_assistant(payload: ChatMessageRequest):

    try:

        result = chat_service.get_reply(
            user_message=payload.message,
            language=payload.language or "en",
            report_context=payload.report_context,
            conversation_history=payload.conversation_history,
            api_key=payload.api_key,
            llm_provider=payload.llm_provider,
        )

        return result

    except Exception as error:

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your chat request.",
        ) from error


# ============================================================
# 7. PRIVACY AND DATA DELETION
# ============================================================

@router.delete(
    "/user-data",
    summary="Privacy Data Deletion",
    tags=["Privacy"],
)
def delete_user_data():

    # No persistent user-data deletion is implemented here.
    # Do not claim that stored patient information was deleted.

    return {
        "status": "not_implemented",
        "message": (
            "This research prototype does not currently implement "
            "persistent user-data deletion. No deletion is claimed."
        ),
    }
