# Model Card: HepatoCare AI Research Classifier

## Model Details
- **Developer**: HepatoCare AI Multidisciplinary Engineering Team
- **Model Version**: `1.0.0-research`
- **Model Type**: Calibrated L2-Regularized Logistic Regression / Ensemble Decision Classifier
- **License**: MIT (Research Prototype)

## Intended Use
- **Primary Intended Use**: Educational research prototype for general liver disease screening pattern identification.
- **Out-of-Scope Use Cases**: Clinical medical diagnosis, prescribing medication, replacing physician consultation, or detecting specific liver pathologies.

## Performance Benchmarks (5-Fold Stratified CV)
- **ROC-AUC**: `0.7453`
- **Sensitivity / Recall**: `0.9351` (High sensitivity prioritized to minimize false negatives)
- **Specificity**: `0.1737`
- **Accuracy**: `0.7135`
- **Brier Score (Calibration Loss)**: `0.1738`

## Explainable AI & Attributions
- Feature attributions calculated via linear/tree contribution vectors relative to dataset reference medians.
- Formatted as plain-language explanations detailing whether each lab metric exerted a positive or stabilizing influence on the screening score.

## Fairness & Ethical Considerations
- Evaluated across Gender (Male vs Female) and Age (<40 vs >=40).
- Female cohort represents 24% of the dataset; statistical uncertainty bounds are explicitly disclosed.
