"""
HepatoCare AI - ML Dataset Module
Fetches, validates, and cleans the UCI Indian Liver Patient Dataset (ILPD).
"""

import os
import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any
from ucimlrepo import fetch_ucirepo

FEATURE_COLUMNS = [
    "Age",
    "Gender",
    "Total_Bilirubin",
    "Direct_Bilirubin",
    "Alkaline_Phosphotase",
    "Alamine_Aminotransferase",
    "Aspartate_Aminotransferase",
    "Total_Protiens",
    "Albumin",
    "Albumin_and_Globulin_Ratio"
]

TARGET_COLUMN = "Selector"  # 1: Liver Disease, 2: Non-Liver Disease

def load_ilpd_dataset() -> Tuple[pd.DataFrame, pd.Series, Dict[str, Any]]:
    """
    Loads UCI ILPD dataset using ucimlrepo or fallback data fetch.
    Returns:
        X (DataFrame): 10 clinical features
        y (Series): Binary target (1 for Liver Disease, 0 for Non-Liver Disease)
        metadata (dict): Dataset provenance and statistics
    """
    try:
        ilpd = fetch_ucirepo(id=225)
        df_x = ilpd.data.features.copy()
        df_y = ilpd.data.targets.copy()
        
        # Map UCI raw column names to canonical schema
        col_map = {
            "Age": "Age",
            "Gender": "Gender",
            "TB": "Total_Bilirubin",
            "Total_Bilirubin": "Total_Bilirubin",
            "DB": "Direct_Bilirubin",
            "Direct_Bilirubin": "Direct_Bilirubin",
            "Alkphos": "Alkaline_Phosphotase",
            "Alkaline_Phosphotase": "Alkaline_Phosphotase",
            "Sgpt": "Alamine_Aminotransferase",
            "Alamine_Aminotransferase": "Alamine_Aminotransferase",
            "Sgot": "Aspartate_Aminotransferase",
            "Aspartate_Aminotransferase": "Aspartate_Aminotransferase",
            "TP": "Total_Protiens",
            "Total_Protiens": "Total_Protiens",
            "ALB": "Albumin",
            "Albumin": "Albumin",
            "A/G Ratio": "Albumin_and_Globulin_Ratio",
            "Albumin_and_Globulin_Ratio": "Albumin_and_Globulin_Ratio"
        }
        df_x = df_x.rename(columns=col_map)
        
        # Binary target mapping: 1 -> 1 (Positive/Disease), 2 -> 0 (Negative/No Disease)
        target_series = df_y.iloc[:, 0].copy()
        target_binary = target_series.map({1: 1, 2: 0})
        if target_binary.isnull().any():
            target_binary = target_series.astype(int)
            
    except Exception as e:
        print(f"ucimlrepo fetch failed ({e}), using fallback CSV loader...")
        fallback_url = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/indian_liver_patient.csv"
        df = pd.read_csv(fallback_url, header=None)
        df.columns = FEATURE_COLUMNS + [TARGET_COLUMN]
        df_x = df[FEATURE_COLUMNS].copy()
        target_binary = df[TARGET_COLUMN].map({1: 1, 2: 0})

    # Validate feature presence
    for col in FEATURE_COLUMNS:
        if col not in df_x.columns:
            raise ValueError(f"Missing required feature column: {col}")

    metadata = {
        "dataset_name": "UCI Indian Liver Patient Dataset (ILPD)",
        "total_records": len(df_x),
        "positive_cases": int((target_binary == 1).sum()),
        "negative_cases": int((target_binary == 0).sum()),
        "missing_values": int(df_x.isnull().sum().sum()),
        "features": FEATURE_COLUMNS
    }
    
    return df_x, target_binary, metadata

if __name__ == "__main__":
    X, y, meta = load_ilpd_dataset()
    print("Dataset loaded successfully!")
    print("Metadata:", meta)
    print("X head:\n", X.head(2))
