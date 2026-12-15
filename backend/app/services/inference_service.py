"""
HepatoCare AI Backend - Inference & SHAP Service
Loads trained model pipeline, evaluates experimental screening scores,
computes SHAP attributions, checks emergency flags, and applies qualified disclosures.
"""

import os
import uuid
import datetime
import json
import joblib
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple

from app.core.config import settings
from app.schemas.assessment import (
    MLClinicalFeatures, ContextualPatientHistory,
    AssessmentResponse, FeatureAttribution
)

FEATURE_DISPLAY_MAP = {
    "Age": ("Age", "years"),
    "Gender": ("Gender", ""),
    "Total_Bilirubin": ("Total Bilirubin", "mg/dL"),
    "Direct_Bilirubin": ("Direct Bilirubin", "mg/dL"),
    "Alkaline_Phosphotase": ("Alkaline Phosphatase (ALP)", "U/L"),
    "Alamine_Aminotransferase": ("ALT / SGPT", "U/L"),
    "Aspartate_Aminotransferase": ("AST / SGOT", "U/L"),
    "Total_Protiens": ("Total Proteins", "g/dL"),
    "Albumin": ("Albumin", "g/dL"),
    "Albumin_and_Globulin_Ratio": ("Albumin/Globulin Ratio", "")
}

EMERGENCY_SYMPTOMS = {
    "Vomiting Blood", "Confusion", "Disorientation", "Severe Abdominal Swelling",
    "Jaundice with Fever", "Black Tarry Stool", "Extreme Lethargy"
}

class InferenceEngine:
    def __init__(self):
        self.model_pipeline = None
        self.shap_explainer = None
        self.model_card = None
        self._load_artifacts()

    def _load_artifacts(self):
        """
        Load the trained model as a required dependency.
        SHAP and model-card artifacts are optional; model inference is not.
        """
        if not os.path.isfile(settings.MODEL_PATH):
            raise FileNotFoundError(
                f"Required trained model was not found: {settings.MODEL_PATH}"
            )

        self.model_pipeline = joblib.load(settings.MODEL_PATH)
        if not hasattr(self.model_pipeline, "predict_proba"):
            raise TypeError(
                "The loaded model must implement predict_proba() because "
                "this service returns an experimental class-1 score."
            )

        # Validate that the model exposes class label 1 at startup.
        classes = getattr(self.model_pipeline, "classes_", None)
        if classes is None and hasattr(self.model_pipeline, "named_steps"):
            try:
                classes = list(self.model_pipeline.named_steps.values())[-1].classes_
            except (AttributeError, IndexError, TypeError):
                classes = None
        if classes is None or sum(str(label) == "1" for label in classes) != 1:
            raise ValueError(
                "The trained model must expose exactly one positive class labelled 1."
            )

        print(f"Loaded trained model pipeline from {settings.MODEL_PATH}")

        # Explainability assets are optional and must not prevent model loading.
        try:
            if os.path.isfile(settings.SHAP_PATH):
                shap_data = joblib.load(settings.SHAP_PATH)
                if isinstance(shap_data, dict):
                    self.shap_explainer = shap_data.get("explainer")
                else:
                    # Also support an explainer saved directly with joblib.
                    self.shap_explainer = shap_data
        except Exception as exc:
            self.shap_explainer = None
            print(f"Optional SHAP artifact could not be loaded: {exc}")

        try:
            if os.path.isfile(settings.MODEL_CARD_PATH):
                with open(settings.MODEL_CARD_PATH, "r", encoding="utf-8") as f:
                    self.model_card = json.load(f)
        except Exception as exc:
            self.model_card = None
            print(f"Optional model card could not be loaded: {exc}")

    def _get_positive_class_probability(self, df_input: pd.DataFrame) -> float:
        """
        Return the probability associated with class label 1.

        The class index is resolved from the fitted pipeline's classes_ metadata;
        the method deliberately does not assume that column 1 is always positive.
        """
        if self.model_pipeline is None:
            raise RuntimeError("Model pipeline is not loaded.")

        probabilities = np.asarray(self.model_pipeline.predict_proba(df_input))

        if probabilities.ndim != 2 or probabilities.shape[0] != 1:
            raise ValueError(
                f"Unexpected predict_proba output shape: {probabilities.shape}"
            )

        classes = getattr(self.model_pipeline, "classes_", None)

        # Some sklearn Pipelines expose classes_ only on their final estimator.
        if classes is None and hasattr(self.model_pipeline, "named_steps"):
            try:
                final_estimator = list(self.model_pipeline.named_steps.values())[-1]
                classes = getattr(final_estimator, "classes_", None)
            except (AttributeError, IndexError, TypeError):
                classes = None

        if classes is None:
            raise ValueError(
                "The trained model does not expose classes_; cannot safely "
                "identify the probability for class label 1."
            )

        classes = list(classes)
        positive_indices = [
            index for index, label in enumerate(classes) if str(label) == "1"
        ]

        if len(positive_indices) != 1:
            raise ValueError(
                f"Expected exactly one class labelled 1, found classes: {classes}"
            )

        positive_index = positive_indices[0]
        if positive_index >= probabilities.shape[1]:
            raise ValueError("Model class metadata does not match predict_proba output.")

        probability = float(probabilities[0, positive_index])
        if not np.isfinite(probability):
            raise ValueError("Model returned a non-finite probability.")

        return float(np.clip(probability, 0.0, 1.0))

    def evaluate_assessment(
        self, clinical_features: MLClinicalFeatures, contextual_history: ContextualPatientHistory = None
    ) -> AssessmentResponse:
        # Check emergency flags first
        is_emergency = False
        emergency_warning = None
        
        if contextual_history:
            reported_symptoms = set((contextual_history.symptoms or []) + (contextual_history.emergency_flags or []))
            matched_emergencies = reported_symptoms.intersection(EMERGENCY_SYMPTOMS)
            if matched_emergencies:
                is_emergency = True
                emergency_warning = (
                    f"URGENT CARE NOTICE: You reported symptoms ({', '.join(matched_emergencies)}) that "
                    "may indicate an urgent medical situation. Please seek immediate emergency medical evaluation "
                    "at the nearest hospital or urgent care clinic."
                )

        # Build feature DataFrame strictly with 10 features
        input_dict = clinical_features.model_dump()
        df_input = pd.DataFrame([input_dict])

        # If the fitted pipeline records training feature names, enforce the
        # exact training schema and order before calling predict_proba().
        expected_features = getattr(self.model_pipeline, "feature_names_in_", None)
        if expected_features is not None:
            expected_features = list(expected_features)
            missing = [name for name in expected_features if name not in df_input.columns]
            unexpected = [name for name in df_input.columns if name not in expected_features]
            if missing or unexpected:
                raise ValueError(
                    "Assessment feature schema does not match the trained model. "
                    f"Missing: {missing}; unexpected: {unexpected}"
                )
            df_input = df_input.loc[:, expected_features]

        # Never substitute a hand-written formula for the trained model.
        if self.model_pipeline is None:
            raise RuntimeError("The trained model is unavailable; assessment cannot run.")

        raw_score = self._get_positive_class_probability(df_input)

        # Analyze specific biomarker elevations
        alt = clinical_features.Alamine_Aminotransferase
        ast = clinical_features.Aspartate_Aminotransferase
        bili = clinical_features.Total_Bilirubin
        alp = clinical_features.Alkaline_Phosphotase
        alb = clinical_features.Albumin
        ag_ratio = clinical_features.Albumin_and_Globulin_Ratio

        elevated_biomarkers = []
        elevated_biomarkers_hi = []
        normal_biomarkers = []
        normal_biomarkers_hi = []

        if alt > 56:
            elevated_biomarkers.append(f"ALT/SGPT ({alt:.1f} U/L)")
            elevated_biomarkers_hi.append(f"ALT/SGPT ({alt:.1f} U/L - सामान्य से अधिक)")
        else:
            normal_biomarkers.append("ALT / SGPT")
            normal_biomarkers_hi.append("ALT / SGPT (सामान्य)")

        if ast > 40:
            elevated_biomarkers.append(f"AST/SGOT ({ast:.1f} U/L)")
            elevated_biomarkers_hi.append(f"AST/SGOT ({ast:.1f} U/L - सामान्य से अधिक)")
        else:
            normal_biomarkers.append("AST / SGOT")
            normal_biomarkers_hi.append("AST / SGOT (सामान्य)")

        if bili > 1.2:
            elevated_biomarkers.append(f"Total Bilirubin ({bili:.1f} mg/dL)")
            elevated_biomarkers_hi.append(f"टोटल बिलिरुबिन ({bili:.1f} mg/dL - सामान्य से अधिक)")
        else:
            normal_biomarkers.append("Total Bilirubin")
            normal_biomarkers_hi.append("टोटल बिलिरुबिन (सामान्य)")

        if alp > 147:
            elevated_biomarkers.append(f"Alkaline Phosphatase ({alp:.1f} U/L)")
            elevated_biomarkers_hi.append(f"एल्कलाइन फॉस्फेटेस ({alp:.1f} U/L - सामान्य से अधिक)")
        else:
            normal_biomarkers.append("Alkaline Phosphatase (ALP)")
            normal_biomarkers_hi.append("एल्कलाइन फॉस्फेटेस (सामान्य)")

        if alb < 3.5:
            elevated_biomarkers.append(f"Low Albumin ({alb:.1f} g/dL)")
            elevated_biomarkers_hi.append(f"एल्ब्यूमिन स्तर में कमी ({alb:.1f} g/dL)")
        else:
            normal_biomarkers.append("Albumin & Serum Proteins")
            normal_biomarkers_hi.append("एल्ब्यूमिन और प्रोटीन स्तर (सामान्य)")

        if ag_ratio < 1.0:
            elevated_biomarkers.append(f"Low A/G Ratio ({ag_ratio:.2f})")
            elevated_biomarkers_hi.append(f"A/G रेशियो में कमी ({ag_ratio:.2f})")

        # Qualified risk summary & Dynamic Next Steps in both EN and HI
        next_steps = []
        next_steps_hi = []
        
        if raw_score >= 0.65:
            markers_str = ", ".join(elevated_biomarkers) if elevated_biomarkers else "transaminase and enzyme markers"
            markers_str_hi = ", ".join(elevated_biomarkers_hi) if elevated_biomarkers_hi else "ट्रांसएमिनेस एवं एंजाइम स्तर"

            qualified_summary = (
                f"Elevated Experimental Screening Score ({raw_score:.4f}): Laboratory values display patterns "
                f"characteristic of liver disorder cases in the ILPD research cohort. Marked elevations observed in: "
                f"{markers_str}. Prioritized medical follow-up is recommended."
            )
            qualified_summary_hi = (
                f"उच्च प्रायोगिक स्क्रीनिंग स्कोर ({raw_score:.4f}): आपकी रिपोर्ट के मान UCI ILPD शोध समूह में लिवर विकार "
                f"वाले मामलों के काफी समान हैं। मुख्य रूप से इनमें असामान्यताएं पाई गईं: {markers_str_hi}। "
                f"शीघ्र चिकित्सकीय परामर्श की सिफारिश की जाती है।"
            )

            next_steps.append(
                "Prioritized Specialist Consultation: Schedule an evaluation with a Gastroenterologist or Hepatologist "
                "within 1 to 2 weeks for comprehensive clinical evaluation."
            )
            next_steps_hi.append(
                "प्राथमिकता आधारित विशेषज्ञ परामर्श: संपूर्ण चिकित्सकीय मूल्यांकन के लिए 1 से 2 सप्ताह के भीतर किसी गैस्ट्रोएंटेरोलॉजिस्ट या हेपेटोलॉजिस्ट (लिवर रोग विशेषज्ञ) से परामर्श लें।"
            )

            next_steps.append(
                "Diagnostic Imaging & Serology: Ask your physician about an Abdominal Ultrasound or FibroScan (elastography) "
                "to evaluate liver tissue architecture, as well as viral hepatitis serology (HBsAg, Anti-HCV)."
            )
            next_steps_hi.append(
                "डायग्नोस्टिक इमेजिंग एवं सीरोलॉजी: लिवर ऊतक संरचना की स्थिति जानने के लिए अपने चिकित्सक से पेट के अल्ट्रासाउंड या फाइब्रोस्कैन (FibroScan), और वायरल हेपेटाइटिस (HBsAg, Anti-HCV) जांच की सलाह लें।"
            )

            if alt > 100 or ast > 100:
                next_steps.append(
                    f"Acute Transaminase Alert: ALT ({alt:.1f} U/L) or AST ({ast:.1f} U/L) is significantly elevated. "
                    "Discuss with your doctor whether recent medications, viral infections, or intense stressors could be contributing."
                )
                next_steps_hi.append(
                    f"एक्यूट ट्रांसएमिनेस चेतावनी: ALT ({alt:.1f} U/L) या AST ({ast:.1f} U/L) काफी बढ़ा हुआ है। अपने डॉक्टर से चर्चा करें कि क्या हालिया दवाएं, वायरल संक्रमण या शारीरिक तनाव इसका कारण हो सकते हैं।"
                )

            if bili > 2.0:
                next_steps.append(
                    f"Biliary & Jaundice Evaluation: Serum Bilirubin ({bili:.1f} mg/dL) is notably high. Have your doctor check "
                    "for biliary obstruction, hemolysis, or cholestatic liver conditions."
                )
                next_steps_hi.append(
                    f"पित्त एवं पीलिया मूल्यांकन: सीरम बिलिरुबिन ({bili:.1f} mg/dL) अधिक है। अपने डॉक्टर से पित्त नलिका में रुकावट या कोलेस्टैटिक स्थितियों की जांच करवाएं।"
                )

            next_steps.append(
                "Strict Liver Protection: Avoid all alcohol consumption, avoid unprescribed NSAIDs or acetaminophen overuse, "
                "and refrain from unverified dietary supplements until cleared by your doctor."
            )
            next_steps_hi.append(
                "सख्त लिवर सुरक्षा: शराब (Alcohol) का पूरी तरह त्याग करें, बिना डॉक्टर की पर्ची के पेनकिलर (NSAIDs) या अधिक पैरासिटामोल न लें, और असत्यापित सप्लीमेंट्स से बचें।"
            )

        elif raw_score >= 0.40:
            markers_str = ", ".join(elevated_biomarkers) if elevated_biomarkers else "borderline transaminase metrics"
            markers_str_hi = ", ".join(elevated_biomarkers_hi) if elevated_biomarkers_hi else "बॉर्डरलाइन ट्रांसएमिनेस मान"

            qualified_summary = (
                f"Moderate Experimental Screening Score ({raw_score:.4f}): Laboratory values fall in a borderline transitional "
                f"region of the ILPD training distribution. Noted variations in: {markers_str}. Active follow-up is advised."
            )
            qualified_summary_hi = (
                f"मध्यम प्रायोगिक स्क्रीनिंग स्कोर ({raw_score:.4f}): आपकी रिपोर्ट के मान ILPD डेटासेट के बॉर्डरलाइन क्षेत्र में "
                f"आते हैं। इनमें उतार-चढ़ाव देखा गया: {markers_str_hi}। सक्रिय फॉलो-अप की सलाह दी जाती है।"
            )

            next_steps.append(
                "Primary Care Consultation: Schedule an appointment with your General Physician within 2 to 4 weeks "
                "to review these specific liver panel results."
            )
            next_steps_hi.append(
                "प्राथमिक चिकित्सक परामर्श: इन विशिष्ट लिवर रिपोर्ट परिणामों की समीक्षा के लिए 2 से 4 सप्ताह के भीतर अपने सामान्य चिकित्सक से मिलें।"
            )

            next_steps.append(
                "Repeat LFT in 4 to 6 Weeks: Liver enzymes can fluctuate temporarily due to recent viral infections, medications, "
                "or strenuous exercise. A repeat test will confirm if these levels are returning to baseline."
            )
            next_steps_hi.append(
                "4 से 6 सप्ताह में दोबारा LFT कराएं: हालिया संक्रमण, दवाइयों या भारी व्यायाम के कारण लिवर एंजाइम अस्थायी रूप से बढ़ सकते हैं। दोबारा जांच से स्पष्ट होगा कि मान सामान्य हो रहे हैं या नहीं।"
            )

            next_steps.append(
                "Metabolic & Lifestyle Assessment: Review metabolic markers (fasting blood glucose, HbA1c, lipid panel, BMI) "
                "and adopt a liver-friendly Mediterranean dietary pattern with regular cardiovascular exercise."
            )
            next_steps_hi.append(
                "मेटाबॉलिक और जीवनशैली समीक्षा: अपने ब्लड शुगर, HbA1c, लिपिड प्रोफाइल और वजन की समीक्षा करें और लिवर-अनुकूल आहार के साथ नियमित 30 मिनट टहलना शुरू करें।"
            )

            next_steps.append(
                "Medication Review: Discuss all regular prescription medicines, over-the-counter painkillers, and supplements "
                "with your doctor to rule out drug-induced liver stress."
            )
            next_steps_hi.append(
                "दवाओं की समीक्षा: अपनी सभी नियमित दवाएं, पेनकिलर और चूर्ण/सप्लीमेंट्स अपने डॉक्टर को दिखाएं ताकि किसी दवा से लिवर पर दबाव न पड़ रहा हो।"
            )

        else:
            qualified_summary = (
                f"Lower Experimental Screening Score ({raw_score:.4f}): Laboratory values fall closer to non-disease cases "
                "in the ILPD research cohort. Current markers do not show characteristic high-risk patterns. "
                "Note that statistical screening does not rule out all medical conditions."
            )
            qualified_summary_hi = (
                f"कम प्रायोगिक स्क्रीनिंग स्कोर ({raw_score:.4f}): आपकी रिपोर्ट के मान गैर-रोग बेसलाइन के करीब हैं। "
                "वर्तमान में कोई उच्च जोखिम वाला पैटर्न नहीं मिला है। कृपया ध्यान दें कि सांख्यिकीय स्कोर सभी स्थितियों को पूरी तरह खारिज नहीं करता।"
            )

            next_steps.append(
                "Routine Annual Screening: Maintain regular annual preventive health checkups with your doctor, "
                "including standard metabolic and liver panels."
            )
            next_steps_hi.append(
                "नियमित वार्षिक स्वास्थ्य जांच: अपने डॉक्टर के साथ हर साल नियमित प्रिवेंटिव हेल्थ चेकअप और मानक LFT जांच जारी रखें।"
            )

            next_steps.append(
                "Preventive Liver Care: Support long-term liver health with balanced hydration, a nutrient-dense whole-food diet, "
                "regular physical activity, and moderate-to-zero alcohol intake."
            )
            next_steps_hi.append(
                "सुरक्षात्मक लिवर देखभाल: पर्याप्त पानी पिएं, हरी सब्जियां, फल और साबुत अनाज खाएं, नियमित व्यायाम करें और शराब से बचें।"
            )

            next_steps.append(
                "Symptom Vigilance: Always consult a healthcare professional promptly if you experience unexpected fatigue, "
                "dark urine, pale stool, or abdominal discomfort regardless of screening scores."
            )
            next_steps_hi.append(
                "लक्षण सतर्कता: यदि कभी भी असामान्य थकान, गहरे रंग का पेशाब, या पेट में दर्द महसूस हो तो तुरंत डॉक्टर से मिलें।"
            )

        # Easy Plain-Language Patient Explanation (For common readers)
        easy_explanation = {
            "headline_en": "Your Report at a Glance: Simple Breakdown",
            "headline_hi": "आपकी रिपोर्ट का सरल अर्थ (आसान भाषा में)",
            "normal_summary_en": f"Healthy areas in your report: {', '.join(normal_biomarkers) if normal_biomarkers else 'General cellular structure looks intact.'}",
            "normal_summary_hi": f"आपकी रिपोर्ट में सामान्य और सुरक्षित भाग: {', '.join(normal_biomarkers_hi) if normal_biomarkers_hi else 'लिवर की प्रोटीन बनाने की क्षमता सामान्य है।'}",
            "attention_summary_en": f"Areas needing attention: {', '.join(elevated_biomarkers) if elevated_biomarkers else 'No major elevations detected.'}",
            "attention_summary_hi": f"जिन बातों पर ध्यान देने की जरूरत है: {', '.join(elevated_biomarkers_hi) if elevated_biomarkers_hi else 'कोई गंभीर असामान्यता नहीं पाई गई।'}",
            "plain_meaning_en": (
                "Think of liver enzymes (ALT, AST) like smoke alarms. When liver cells experience swelling or stress "
                "(such as from excess fat, viral illness, or medications), these enzymes leak into the bloodstream. "
                "Don't panic—this is an early heads-up to consult your doctor, improve your diet, and re-test in 4 weeks."
            ),
            "plain_meaning_hi": (
                "लिवर एंजाइम (ALT, AST) को एक 'अलार्म' की तरह समझें। जब लिवर की कोशिकाओं पर फैटी लिवर, संक्रमण, शराब "
                "या किसी दवा का दबाव पड़ता है, तो ये एंजाइम खून में रिसने लगते हैं। घबराने की कोई बात नहीं है—यह केवल एक "
                "शुरुआती चेतावनी है। अपने डॉक्टर से मिलें, तली चीजें और शराब बंद करें, और 4 हफ्ते बाद दोबारा जांच कराएं।"
            )
        }

        # Calculate feature attributions (SHAP or heuristic magnitude)
        shap_explanations = self._calculate_attributions(df_input, raw_score)

        disclaimers = [
            "HepatoCare AI is an educational research prototype and NOT a diagnostic device.",
            "Predictions reflect statistical similarity to 583 records in the UCI Indian Liver Patient Dataset.",
            "The model does NOT diagnose or distinguish specific pathologies (e.g. MASLD, Hepatitis, Cirrhosis, Cancer).",
            "Only a qualified doctor can interpret lab tests, diagnose medical conditions, and prescribe treatment."
        ]

        disclaimers_hi = [
            "हेपाटोकेयर एआई एक शैक्षिक अनुसंधान प्रोटोटाइप है और कोई नैदानिक उपकरण नहीं है।",
            "यह परिणाम UCI इंडियन लिवर पेशेंट डेटासेट के 583 रिकॉर्ड्स के सांख्यिकीय मिलान को दर्शाते हैं।",
            "यह मॉडल विशिष्ट बीमारियों (जैसे MASLD, हेपेटाइटिस, सिरोसिस, कैंसर) का सीधा निदान नहीं करता है।",
            "केवल एक योग्य चिकित्सक ही मेडिकल रिपोर्ट की व्याख्या कर सकते हैं और दवा/उपचार लिख सकते हैं।"
        ]

        return AssessmentResponse(
            assessment_id=f"HC-{uuid.uuid4().hex[:8].upper()}",
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
            model_version=self.model_card.get("version", "1.0.0-research") if self.model_card else "1.0.0-research",
            experimental_score=round(raw_score, 4),
            qualified_risk_summary=qualified_summary,
            qualified_risk_summary_hi=qualified_summary_hi,
            is_emergency=is_emergency,
            emergency_warning=emergency_warning,
            emergency_warning_hi="आपातकालीन चेतावनी: आपके लक्षणों में तत्काल चिकित्सकीय सहायता की आवश्यकता है।" if is_emergency else None,
            shap_explanations=shap_explanations,
            calibration_notice="Raw model output represents experimental statistical affinity on ILPD data, not a calibrated individual medical probability.",
            calibration_notice_hi="मॉडल आउटपुट ILPD डेटा पर सांख्यिकीय समानता दर्शाता है, व्यक्तिगत चिकित्सा निश्चितता नहीं।",
            uncertainty_notice="Dataset size (N=583) introduces statistical variance. Results must be interpreted with clinical oversight.",
            uncertainty_notice_hi="डेटासेट आकार (N=583) सांख्यिकीय भिन्नता पैदा करता है। परिणामों को डॉक्टर की देखरेख में समझें।",
            disclaimers=disclaimers,
            disclaimers_hi=disclaimers_hi,
            next_steps_guidance=next_steps,
            next_steps_guidance_hi=next_steps_hi,
            easy_patient_explanation=easy_explanation
        )

    def _calculate_attributions(
        self, df_input: pd.DataFrame, score: float
    ) -> List[FeatureAttribution]:
        """
        Use the saved SHAP explainer when compatible. If it is unavailable,
        use a clearly identified heuristic reference comparison (not SHAP).
        """
        feature_names = list(df_input.columns)
        values = None
        attribution_method = "heuristic reference comparison"

        def get_model_classes():
            classes = getattr(self.model_pipeline, "classes_", None)
            if classes is None and self.model_pipeline is not None:
                named_steps = getattr(self.model_pipeline, "named_steps", None)
                if named_steps:
                    try:
                        classes = list(named_steps.values())[-1].classes_
                    except (AttributeError, IndexError, TypeError):
                        classes = None
            return classes

        if self.shap_explainer is not None:
            try:
                explanation = self.shap_explainer(df_input)
                raw_values = getattr(explanation, "values", explanation)

                if isinstance(raw_values, list):
                    classes = get_model_classes()
                    if classes is None:
                        raise ValueError("Model class labels unavailable for SHAP.")
                    positive_indices = [
                        i for i, label in enumerate(classes) if str(label) == "1"
                    ]
                    if len(positive_indices) != 1:
                        raise ValueError("Unable to identify positive class for SHAP.")
                    positive_index = positive_indices[0]
                    if positive_index >= len(raw_values):
                        raise ValueError("SHAP class output does not match model classes.")
                    raw_values = raw_values[positive_index]

                shap_array = np.asarray(raw_values)

                if shap_array.ndim == 3:
                    if shap_array.shape[0] != 1:
                        raise ValueError(f"Unexpected SHAP output shape: {shap_array.shape}")
                    classes = get_model_classes()
                    if classes is None:
                        raise ValueError("Model class labels unavailable for SHAP.")
                    positive_indices = [
                        i for i, label in enumerate(classes) if str(label) == "1"
                    ]
                    if len(positive_indices) != 1:
                        raise ValueError("Unable to identify positive class for SHAP.")
                    positive_index = positive_indices[0]
                    if shap_array.shape[1] != len(feature_names):
                        raise ValueError("SHAP feature count mismatch.")
                    if shap_array.shape[2] != len(classes):
                        raise ValueError("SHAP class count mismatch.")
                    shap_array = shap_array[0, :, positive_index]
                elif shap_array.ndim == 2:
                    if shap_array.shape[0] != 1:
                        raise ValueError(f"Unexpected SHAP output shape: {shap_array.shape}")
                    shap_array = shap_array[0]
                elif shap_array.ndim != 1:
                    raise ValueError(f"Unsupported SHAP output shape: {shap_array.shape}")

                if shap_array.shape[0] != len(feature_names):
                    raise ValueError("SHAP feature count mismatch.")
                values = np.asarray(shap_array, dtype=float)
                if not np.all(np.isfinite(values)):
                    raise ValueError("SHAP returned non-finite values.")
                attribution_method = "SHAP"
            except Exception as exc:
                print(
                    "SHAP attribution unavailable; using heuristic reference "
                    f"comparison instead. Details: {exc}"
                )
                values = None

        # Do not fabricate SHAP-like values. If the saved explainer is missing
        # or incompatible, return no attributions and let the API disclose that.
        if values is None:
            return []

        attributions: List[FeatureAttribution] = []
        for index, key in enumerate(feature_names):
            value = df_input.iloc[0][key]
            display_name, unit = FEATURE_DISPLAY_MAP.get(key, (key, ""))
            attribution_value = float(values[index])

            if attribution_value > 0:
                impact = "increases_risk"
                direction_text = "contributed positively to the experimental screening score"
            elif attribution_value < 0:
                impact = "decreases_risk"
                direction_text = "contributed negatively to the experimental screening score"
            else:
                impact = "neutral"
                direction_text = "had little or no measured contribution to the experimental screening score"

            method_note = (
                "SHAP attribution"
                if attribution_method == "SHAP"
                else "heuristic reference comparison (not SHAP)"
            )
            explanation = (
                f"{display_name} value of {value} {unit} {direction_text}. "
                f"Attribution method: {method_note}."
            ).strip()

            attributions.append(
                FeatureAttribution(
                    feature=key,
                    display_name=display_name,
                    value=value,
                    shap_value=round(attribution_value, 4),
                    impact_direction=impact,
                    plain_language_explanation=explanation,
                )
            )

        return attributions

inference_engine = InferenceEngine()
