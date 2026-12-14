# Datasheet for Dataset: UCI Indian Liver Patient Dataset (ILPD)

## 1. Motivation
- **Creator**: Collected from Andhra Pradesh region, India.
- **Purpose**: Research screening dataset evaluating demographic and clinical laboratory parameters for general liver disease status classification.

## 2. Composition
- **Total Instances**: 583 records (416 positive liver disease cases, 167 non-liver disease cases).
- **Features**: 10 clinical parameters:
  1. `Age`: Patient age in years
  2. `Gender`: Male / Female
  3. `Total_Bilirubin` (TB): mg/dL
  4. `Direct_Bilirubin` (DB): mg/dL
  5. `Alkaline_Phosphotase` (Alkphos): U/L
  6. `Alamine_Aminotransferase` (ALT / SGPT): U/L
  7. `Aspartate_Aminotransferase` (AST / SGOT): U/L
  8. `Total_Protiens` (TP): g/dL
  9. `Albumin` (ALB): g/dL
  10. `Albumin_and_Globulin_Ratio` (A/G Ratio): Ratio
- **Missing Values**: 4 missing values in `Albumin_and_Globulin_Ratio` (imputed using median during training fold fitting).

## 3. Data Limitations & Biases
- **Geographic Bias**: Data sampled exclusively from Andhra Pradesh, India; may not generalize globally.
- **Class Imbalance**: 71.4% positive vs 28.6% negative.
- **Label Scope**: Binary classification label (`Selector`) representing general liver disease status. Does **NOT** differentiate specific pathologies (e.g. MASLD, Hepatitis B/C, Cirrhosis, Hepatocellular Carcinoma).
