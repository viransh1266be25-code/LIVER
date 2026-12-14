export interface MLClinicalFeatures {
  Age: number;
  Gender: string;
  Total_Bilirubin: number;
  Direct_Bilirubin: number;
  Alkaline_Phosphotase: number;
  Alamine_Aminotransferase: number;
  Aspartate_Aminotransferase: number;
  Total_Protiens: number;
  Albumin: number;
  Albumin_and_Globulin_Ratio: number;
}

export interface ContextualPatientHistory {
  symptoms: string[];
  medical_history: string[];
  alcohol_consumption?: string;
  emergency_flags: string[];
}

export interface AssessmentRequestPayload {
  clinical_features: MLClinicalFeatures;
  contextual_history?: ContextualPatientHistory;
  consent_given: boolean;
}

export interface FeatureAttribution {
  feature: string;
  display_name: string;
  value: any;
  shap_value: number;
  impact_direction: 'increases_risk' | 'decreases_risk';
  plain_language_explanation: string;
}

export interface EasyPatientExplanation {
  headline_en: string;
  headline_hi: string;
  normal_summary_en: string;
  normal_summary_hi: string;
  attention_summary_en: string;
  attention_summary_hi: string;
  plain_meaning_en: string;
  plain_meaning_hi: string;
}

export interface AssessmentResponse {
  assessment_id: string;
  timestamp: string;
  model_version: string;
  experimental_score: number;
  qualified_risk_summary: string;
  qualified_risk_summary_hi?: string;
  is_emergency: boolean;
  emergency_warning?: string;
  emergency_warning_hi?: string;
  shap_explanations: FeatureAttribution[];
  calibration_notice: string;
  calibration_notice_hi?: string;
  uncertainty_notice: string;
  uncertainty_notice_hi?: string;
  disclaimers: string[];
  disclaimers_hi?: string[];
  next_steps_guidance: string[];
  next_steps_guidance_hi?: string[];
  easy_patient_explanation?: EasyPatientExplanation;
}

export interface ExtractedLabValue {
  field_key: string;
  label: string;
  extracted_value?: number;
  unit: string;
  confidence: number;
  is_ambiguous: boolean;
  normal_range: string;
}

export interface LabExtractionResponse {
  file_name: string;
  extracted_fields: ExtractedLabValue[];
  requires_user_confirmation: boolean;
  extraction_note: string;
}

export interface ModelCardInfo {
  model_name: string;
  version: string;
  intended_use: string;
  dataset: {
    dataset_name: string;
    total_records: number;
    positive_cases: number;
    negative_cases: number;
  };
  selected_model: string;
  benchmark_comparison: Record<string, {
    roc_auc: number;
    pr_auc: number;
    sensitivity_recall: number;
    specificity: number;
    accuracy: number;
    brier_score_loss: number;
  }>;
  final_evaluation_metrics: {
    roc_auc: number;
    pr_auc: number;
    sensitivity_recall: number;
    specificity: number;
    accuracy: number;
    brier_score_loss: number;
  };
  fairness_evaluation: Record<string, {
    sample_size: number;
    metrics: {
      roc_auc: number;
      sensitivity_recall: number;
      specificity: number;
    }
  }>;
  limitations: string[];
}
