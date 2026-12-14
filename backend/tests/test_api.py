"""
HepatoCare AI Backend - API Test Suite
Tests endpoints for validation, consent requirements, input schema isolation,
and emergency warning alerts.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["service"] == "HepatoCare AI"

def test_model_info_endpoint():
    response = client.get("/api/v1/model-info")
    assert response.status_code == 200
    data = response.json()
    assert "model_name" in data
    assert "dataset" in data

def test_assessment_without_consent():
    payload = {
        "clinical_features": {
            "Age": 45,
            "Gender": "Male",
            "Total_Bilirubin": 1.2,
            "Direct_Bilirubin": 0.4,
            "Alkaline_Phosphotase": 210,
            "Alamine_Aminotransferase": 45,
            "Aspartate_Aminotransferase": 42,
            "Total_Protiens": 6.8,
            "Albumin": 3.4,
            "Albumin_and_Globulin_Ratio": 1.0
        },
        "consent_given": False
    }
    response = client.post("/api/v1/assessments", json=payload)
    assert response.status_code == 400
    assert "consent is required" in response.json()["detail"].lower()

def test_valid_assessment_submission():
    payload = {
        "clinical_features": {
            "Age": 50,
            "Gender": "Male",
            "Total_Bilirubin": 2.5,
            "Direct_Bilirubin": 1.1,
            "Alkaline_Phosphotase": 280,
            "Alamine_Aminotransferase": 85,
            "Aspartate_Aminotransferase": 90,
            "Total_Protiens": 6.2,
            "Albumin": 3.0,
            "Albumin_and_Globulin_Ratio": 0.9
        },
        "contextual_history": {
            "symptoms": ["Fatigue", "Loss of Appetite"]
        },
        "consent_given": True
    }
    response = client.post("/api/v1/assessments", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "assessment_id" in data
    assert 0.0 <= data["experimental_score"] <= 1.0
    assert len(data["shap_explanations"]) == 10
    assert data["is_emergency"] is False

def test_emergency_warning_trigger():
    payload = {
        "clinical_features": {
            "Age": 55,
            "Gender": "Female",
            "Total_Bilirubin": 3.5,
            "Direct_Bilirubin": 1.8,
            "Alkaline_Phosphotase": 310,
            "Alamine_Aminotransferase": 110,
            "Aspartate_Aminotransferase": 125,
            "Total_Protiens": 5.9,
            "Albumin": 2.8,
            "Albumin_and_Globulin_Ratio": 0.8
        },
        "contextual_history": {
            "symptoms": ["Vomiting Blood", "Confusion"]
        },
        "consent_given": True
    }
    response = client.post("/api/v1/assessments", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_emergency"] is True
    assert "URGENT CARE NOTICE" in data["emergency_warning"]
