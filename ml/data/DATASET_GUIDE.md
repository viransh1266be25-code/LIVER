# UCI Indian Liver Patient Dataset (ILPD) - Quick Reference Guide

## 1. Dataset Overview
- **Name:** Indian Liver Patient Dataset (ILPD)
- **Source:** UCI Machine Learning Repository (Dataset ID: 225)
- **Collection Location:** North East of Andhra Pradesh, India
- **File Location in Project:** `ml/data/indian_liver_patient.csv`
- **Total Records (Rows):** 583
- **Total Features (Columns):** 10 Features + 1 Target Label = 11 Columns

## 2. Class Distribution (Target Variable)
- **Positive Cases (`1` - Liver Disease):** 416 (71.4%)
- **Negative Cases (`0` - Non-Liver Disease / Healthy):** 167 (28.6%)
- **Class Imbalance:** Handled during training using stratified cross-validation and probability calibration.

## 3. Feature Descriptions

| # | Column Name | Medical / Clinical Name | Typical Normal Range | Role in Liver Assessment |
|---|---|---|---|---|
| 1 | `Age` | Patient Age | 1 - 90 years | Age demographic risk factor |
| 2 | `Gender` | Gender | Male / Female | Biological sex factor (Male: ~75%, Female: ~25%) |
| 3 | `Total_Bilirubin` | Total Bilirubin | 0.3 - 1.2 mg/dL | Breakdown of red blood cells; elevated in jaundice |
| 4 | `Direct_Bilirubin` | Conjugated Bilirubin | 0.0 - 0.4 mg/dL | Processed by liver; rises in bile duct blockage |
| 5 | `Alkaline_Phosphotase` | ALP | 44 - 147 U/L | Enzyme in bile ducts & bones; elevated in cholestasis |
| 6 | `Alamine_Aminotransferase` | ALT / SGPT | 7 - 56 U/L | Key intracellular liver enzyme; leaks on liver injury |
| 7 | `Aspartate_Aminotransferase` | AST / SGOT | 10 - 40 U/L | Transaminase in liver & muscles; high in alcoholic stress |
| 8 | `Total_Protiens` | Total Proteins | 6.0 - 8.3 g/dL | Measures albumin & globulin in bloodstream |
| 9 | `Albumin` | Serum Albumin | 3.5 - 5.0 g/dL | Measures true liver manufacturing/synthetic function |
| 10 | `Albumin_and_Globulin_Ratio` | A/G Ratio | 1.0 - 2.0 | Balance of proteins; inverted (<1.0) in cirrhosis |
| 11 | `Target_Liver_Disease` | Target Label | `1` = Disease, `0` = Healthy | Binary classification target |

## 4. Missing Value Treatment
- Only **4 rows** in `Albumin_and_Globulin_Ratio` have missing values.
- In our ML pipeline (`pipeline_models.py`), these are imputed using **Median Imputer** (`SimpleImputer(strategy='median')`), ensuring zero data leakage.

## 5. Typical Teacher / Viva Questions & How to Answer

### Q1: "Which dataset did you use for training?"
> **Answer:** "We used the benchmark **UCI Indian Liver Patient Dataset (ILPD)** from the UC Irvine Machine Learning Repository. It contains 583 clinical records collected from patients in India, with 10 diagnostic blood test biomarkers and 1 binary outcome label."

### Q2: "What are the features in your dataset?"
> **Answer:** "The dataset consists of 10 standard Liver Function Test (LFT) clinical biomarkers: Age, Gender, Total Bilirubin, Direct Bilirubin, ALP, ALT (SGPT), AST (SGOT), Total Proteins, Albumin, and the A/G Ratio."

### Q3: "Is there any class imbalance and how did you handle it?"
> **Answer:** "Yes, 416 patients have liver conditions and 167 are healthy (~71% to 29%). We handled this using stratified 5-fold cross-validation, evaluated PR-AUC alongside ROC-AUC, and calibrated the predicted probabilities so the risk outputs are reliable."

### Q4: "Where is the dataset saved in your code?"
> **Answer:** "The raw and processed CSV is stored at `ml/data/indian_liver_patient.csv`. The loading logic is encapsulated in `ml/src/dataset.py`."
