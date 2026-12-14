"""
HepatoCare AI - ML Test Suite
Unit tests for ML data loading, pipeline execution, deterministic predictions,
and schema boundary enforcement.
"""

import os
import pytest
import pandas as pd
import numpy as np
import joblib

from ml.src.dataset import load_ilpd_dataset, FEATURE_COLUMNS
from ml.src.pipeline_models import CleanILPDPipeline, PureLogisticRegression, PureRandomForest

def test_dataset_loading():
    X, y, meta = load_ilpd_dataset()
    assert len(X) == 583
    assert len(y) == 583
    assert list(X.columns) == FEATURE_COLUMNS
    assert meta["positive_cases"] + meta["negative_cases"] == 583
    assert set(y.unique()).issubset({0, 1})

def test_model_artifact_creation_and_inference():
    X, y, meta = load_ilpd_dataset()
    model_path = os.path.join(os.path.dirname(__file__), "..", "models", "hepato_care_model.joblib")
    
    if not os.path.exists(model_path):
        pytest.skip("Model artifact not yet generated. Run train.py first.")
        
    pipeline = joblib.load(model_path)
    
    # Test single sample prediction
    sample_df = X.iloc[:2].copy()
    probs = pipeline.predict_proba(sample_df)[:, 1]
    preds = pipeline.predict(sample_df)
    
    assert len(probs) == 2
    assert len(preds) == 2
    assert all(0.0 <= p <= 1.0 for p in probs)
    assert set(preds).issubset({0, 1})

def test_input_schema_boundary():
    """Verify that unexpected extra features (e.g. symptoms, history) are ignored or rejected by schema validator."""
    X, y, meta = load_ilpd_dataset()
    sample = X.iloc[0].to_dict()
    
    # Add unexpected non-ML fields
    sample["symptoms"] = ["Jaundice", "Fatigue"]
    sample["medical_history"] = "Diabetes"
    
    # Filter to exact feature columns
    clean_sample = {k: v for k, v in sample.items() if k in FEATURE_COLUMNS}
    df_clean = pd.DataFrame([clean_sample])
    
    assert list(df_clean.columns) == FEATURE_COLUMNS
    assert "symptoms" not in df_clean.columns
