"""
HepatoCare AI Backend - Medical Education Service
Serves medically reviewed educational topics, LFT reference guides,
and emergency triage guidance.
"""

from typing import List, Dict, Any

EDUCATION_TOPICS = [
    {
        "id": "masld-fatty-liver",
        "title": "Metabolic Dysfunction-Associated Steatotic Liver Disease (MASLD)",
        "summary": "Formerly known as NAFLD, MASLD occurs when excess fat accumulates in liver cells, often associated with metabolic factors like obesity and insulin resistance.",
        "key_facts": [
            "Affects up to 25-30% of adults worldwide.",
            "Often asymptomatic in early stages.",
            "Can be managed or reversed through healthy diet, weight management, and physical activity."
        ],
        "category": "Condition Overview",
        "last_reviewed": "2026-01-15"
    },
    {
        "id": "viral-hepatitis",
        "title": "Viral Hepatitis (Hepatitis A, B, C, D, E)",
        "summary": "Inflammation of the liver caused by viral infections. Hepatitis B and C can become chronic and require long-term medical monitoring.",
        "key_facts": [
            "Hepatitis A and E are typically spread via contaminated food/water.",
            "Hepatitis B and C are bloodborne viruses with effective antiviral treatments and vaccines (for Hep B).",
            "Screening tests are recommended for high-risk populations."
        ],
        "category": "Infectious Diseases",
        "last_reviewed": "2026-01-15"
    },
    {
        "id": "fibrosis-cirrhosis",
        "title": "Liver Fibrosis & Cirrhosis",
        "summary": "Fibrosis refers to liver tissue scarring caused by long-term inflammation. Advanced scarring leads to cirrhosis, impacting normal liver function.",
        "key_facts": [
            "Early-stage fibrosis can be halted or reversed if the underlying cause is addressed.",
            "Cirrhosis requires specialist gastroenterologist/hepatologist care.",
            "Regular screening helps identify liver changes before symptoms develop."
        ],
        "category": "Pathology Progression",
        "last_reviewed": "2026-01-15"
    },
    {
        "id": "lft-explanation",
        "title": "Understanding Liver Function Tests (LFTs)",
        "summary": "LFTs measure enzymes and proteins in the blood to evaluate liver health and cellular integrity.",
        "key_facts": [
            "ALT & AST: Enzymes released when liver cells are stressed or inflamed.",
            "Bilirubin: Waste product from red blood cell breakdown; elevated levels cause jaundice.",
            "Albumin & Total Protein: Proteins synthesized by the liver indicating synthetic capacity."
        ],
        "category": "Diagnostics & Labs",
        "last_reviewed": "2026-01-15"
    },
    {
        "id": "emergency-red-flags",
        "title": "Emergency Warning Signs Requiring Urgent Care",
        "summary": "Certain severe symptoms warrant immediate emergency medical evaluation rather than routine outpatient visits.",
        "key_facts": [
            "Vomiting blood or coffee-ground material (hematemesis).",
            "Sudden severe confusion, lethargy, or memory loss (hepatic encephalopathy).",
            "Rapidly worsening jaundice accompanied by fever or severe right upper quadrant pain.",
            "Black tarry stools or severe abdominal fluid swelling (ascites)."
        ],
        "category": "Urgent Care Triage",
        "last_reviewed": "2026-01-15"
    }
]

LFT_REFERENCE_RANGES = [
    {"parameter": "Total Bilirubin", "range": "0.3 - 1.2 mg/dL", "significance": "Evaluates bile excretion and red cell breakdown."},
    {"parameter": "Direct Bilirubin", "range": "0.0 - 0.4 mg/dL", "significance": "Conjugated bilirubin processed by liver cells."},
    {"parameter": "Alkaline Phosphatase (ALP)", "range": "44 - 147 U/L", "significance": "Enzyme related to bile ducts and bone turnover."},
    {"parameter": "ALT (SGPT)", "range": "7 - 56 U/L", "significance": "Key liver-specific enzyme for cellular stress."},
    {"parameter": "AST (SGOT)", "range": "10 - 40 U/L", "significance": "Enzyme present in liver, heart, and muscle tissue."},
    {"parameter": "Total Proteins", "range": "6.0 - 8.3 g/dL", "significance": "Total circulating proteins synthesized by liver/immune system."},
    {"parameter": "Albumin", "range": "3.5 - 5.0 g/dL", "significance": "Main protein produced by liver; maintains fluid balance."}
]

def get_education_content() -> Dict[str, Any]:
    return {
        "topics": EDUCATION_TOPICS,
        "lft_reference_ranges": LFT_REFERENCE_RANGES,
        "emergency_disclaimer": "If you experience vomiting blood, severe confusion, or black tarry stools, seek immediate emergency medical care."
    }
