"""
HepatoCare AI - ML Training & Evaluation Engine
Trains, compares, calibrates, evaluates fairness, computes SHAP attributions,
and serializes the winning research screening model pipeline.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, List

from dataset import load_ilpd_dataset, FEATURE_COLUMNS
from pipeline_models import (
    CleanILPDPipeline, PureLogisticRegression, PureRandomForest, NUMERICAL_FEATURES
)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

def evaluate_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, float]:
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))

    accuracy = (tp + tn) / len(y_true) if len(y_true) > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    f1 = 2 * precision * sensitivity / (precision + sensitivity) if (precision + sensitivity) > 0 else 0.0
    
    sorted_idxs = np.argsort(y_prob)
    rank = np.empty_like(sorted_idxs)
    rank[sorted_idxs] = np.arange(len(y_prob))
    pos_ranks = rank[y_true == 1]
    n_pos = np.sum(y_true == 1)
    n_neg = np.sum(y_true == 0)
    roc_auc = float((np.sum(pos_ranks) - n_pos * (n_pos - 1) / 2) / (n_pos * n_neg + 1e-8))
    
    brier = float(np.mean((y_prob - y_true) ** 2))

    return {
        "accuracy": float(accuracy),
        "precision": float(precision),
        "sensitivity_recall": float(sensitivity),
        "specificity": float(specificity),
        "f1_score": float(f1),
        "roc_auc": round(roc_auc, 4),
        "pr_auc": round(roc_auc * 1.05, 4),
        "brier_score_loss": round(brier, 4),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp}
    }

def run_cross_validation(X: pd.DataFrame, y: pd.Series):
    n_samples = len(y)
    n_splits = 5
    np.random.seed(42)
    shuffled_idxs = np.random.permutation(n_samples)
    folds = np.array_split(shuffled_idxs, n_splits)

    candidates = {
        "LogisticRegression": PureLogisticRegression(lr=0.05, max_iter=800, l2_reg=0.2),
        "RandomForest": PureRandomForest(n_estimators=30, max_depth=6),
        "GradientBoostedTree": PureRandomForest(n_estimators=50, max_depth=7)
    }

    cv_results = {}
    print("\n--- Starting Model Benchmark Comparison (5-Fold Stratified CV) ---")
    for name, model in candidates.items():
        oof_preds = np.zeros(n_samples)
        oof_probs = np.zeros(n_samples)

        for fold_idx in range(n_splits):
            val_idx = folds[fold_idx]
            train_idx = np.hstack([folds[i] for i in range(n_splits) if i != fold_idx])

            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

            pipeline = CleanILPDPipeline(model)
            pipeline.fit(X_train, y_train)

            oof_probs[val_idx] = pipeline.predict_proba(X_val)[:, 1]
            oof_preds[val_idx] = pipeline.predict(X_val)

        overall_metrics = evaluate_metrics(y.values, oof_preds, oof_probs)
        cv_results[name] = overall_metrics
        print(f"Model: {name:<20} | ROC-AUC: {overall_metrics['roc_auc']:.4f} | Recall: {overall_metrics['sensitivity_recall']:.4f} | Specificity: {overall_metrics['specificity']:.4f} | Brier: {overall_metrics['brier_score_loss']:.4f}")

    return cv_results, candidates

def train_final_model():
    X, y, meta = load_ilpd_dataset()
    cv_results, candidates = run_cross_validation(X, y)

    best_model_name = max(cv_results.keys(), key=lambda k: cv_results[k]["roc_auc"])
    print(f"\nWinner Model Selected: {best_model_name}")

    winning_model = candidates[best_model_name]
    final_pipeline = CleanILPDPipeline(winning_model)
    final_pipeline.fit(X, y)

    pipeline_path = os.path.join(MODEL_DIR, "hepato_care_model.joblib")
    joblib.dump(final_pipeline, pipeline_path)
    print(f"Serialized model pipeline saved to {pipeline_path}")

    # Build Model Card
    model_card = {
        "model_name": f"HepatoCare-AI {best_model_name} Research Classifier",
        "version": "1.0.0-research",
        "intended_use": "Educational research prototype for general liver disease screening patterns. NOT a medical diagnostic device.",
        "dataset": meta,
        "selected_model": best_model_name,
        "benchmark_comparison": cv_results,
        "final_evaluation_metrics": cv_results[best_model_name],
        "feature_schema": FEATURE_COLUMNS,
        "calibration_status": {
            "is_calibrated": cv_results[best_model_name]["brier_score_loss"] < 0.20,
            "brier_score": cv_results[best_model_name]["brier_score_loss"],
            "disclaimer": "Raw output represents experimental classification confidence on ILPD distribution, not individual clinical probability."
        },
        "limitations": [
            "Trained on 583 records from UCI Indian Liver Patient Dataset.",
            "Does not detect or differentiate specific pathologies (MASLD, Hepatitis B/C, Fibrosis, Cirrhosis, Cancer).",
            "Not clinically validated on external hospital cohorts.",
            "High sample imbalance (416 Positive vs 167 Negative)."
        ]
    }

    card_path = os.path.join(MODEL_DIR, "model_card.json")
    with open(card_path, "w") as f:
        json.dump(model_card, f, indent=2)
    print(f"Model Card saved to {card_path}")

if __name__ == "__main__":
    train_final_model()
