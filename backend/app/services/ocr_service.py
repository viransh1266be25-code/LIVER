"""
HepatoCare AI Backend - OCR & Lab Report Extraction Service
Parses uploaded PDF and Image lab reports using genuine text/table extraction.
Implements strict medical document validation to reject non-LFT documents.
NEVER substitutes dummy/default numbers for missing patient data.
"""

import os
import re
import io
import subprocess
import tempfile
from typing import List, Optional, Tuple, Dict, Any
import pdfplumber
import pypdf
from app.schemas.assessment import ExtractedLabValue, LabExtractionResponse

# Comprehensive Clinical Patterns for LFT Lab Reports
# Covers Indian and International lab formats (Dr Lal PathLabs, SRL, Apollo, Quest, Metropolis, etc.)
LAB_DEFINITIONS = {
    "Total_Bilirubin": {
        "label": "Total Bilirubin",
        "aliases": [
            r"bilirubin\s*[-–—:]?\s*total",
            r"total\s*bilirubin",
            r"s\.?\s*bilirubin\s*[-–—:]?\s*total",
            r"serum\s*bilirubin\s*[-–—:]?\s*total",
            r"\bt\.?\s*bilirubin\b",
            r"\btb\b",
            r"\bt\.?\s*bili\b",
            r"bilirubin\s*\(total\)",
            r"total\s*serum\s*bilirubin",
            r"bili\s*total"
        ],
        "unit": "mg/dL",
        "normal_range": "0.3 - 1.2 mg/dL",
        "min_val": 0.05,
        "max_val": 50.0
    },
    "Direct_Bilirubin": {
        "label": "Direct Bilirubin",
        "aliases": [
            r"bilirubin\s*[-–—:]?\s*direct",
            r"direct\s*bilirubin",
            r"conjugated\s*bilirubin",
            r"s\.?\s*bilirubin\s*[-–—:]?\s*direct",
            r"\bd\.?\s*bilirubin\b",
            r"\bdb\b",
            r"\bd\.?\s*bili\b",
            r"bilirubin\s*\(direct\)",
            r"direct\s*serum\s*bilirubin",
            r"bili\s*direct"
        ],
        "unit": "mg/dL",
        "normal_range": "0.0 - 0.4 mg/dL",
        "min_val": 0.0,
        "max_val": 30.0
    },
    "Alkaline_Phosphotase": {
        "label": "Alkaline Phosphatase (ALP)",
        "aliases": [
            r"alkaline\s*phosphatase",
            r"alkaline\s*phosphotase",
            r"alk\.?\s*phosphatase",
            r"alk\.?\s*phos",
            r"\balp\b",
            r"\balkphos\b",
            r"s\.?\s*alkaline\s*phosphatase",
            r"\bsap\b",
            r"serum\s*alkaline",
            r"alkaline\s*phosphate"
        ],
        "unit": "U/L",
        "normal_range": "44 - 147 U/L",
        "min_val": 10.0,
        "max_val": 3000.0
    },
    "Alamine_Aminotransferase": {
        "label": "ALT / SGPT",
        "aliases": [
            r"sgpt\s*[\(/]?\s*alt\s*[\)]?",
            r"alt\s*[\(/]?\s*sgpt\s*[\)]?",
            r"alamine\s*aminotransferase",
            r"alanine\s*aminotransferase",
            r"alanine\s*transaminase",
            r"\bsgpt\b",
            r"\balt\b",
            r"\balat\b",
            r"s\.g\.p\.t",
            r"serum\s*gpt",
            r"alanine\s*amino\s*transferase"
        ],
        "unit": "U/L",
        "normal_range": "7 - 56 U/L",
        "min_val": 2.0,
        "max_val": 3000.0
    },
    "Aspartate_Aminotransferase": {
        "label": "AST / SGOT",
        "aliases": [
            r"sgot\s*[\(/]?\s*ast\s*[\)]?",
            r"ast\s*[\(/]?\s*sgot\s*[\)]?",
            r"aspartate\s*aminotransferase",
            r"aspartate\s*transaminase",
            r"\bsgot\b",
            r"\bast\b",
            r"\basat\b",
            r"s\.g\.o\.t",
            r"serum\s*got",
            r"aspartate\s*amino\s*transferase"
        ],
        "unit": "U/L",
        "normal_range": "10 - 40 U/L",
        "min_val": 2.0,
        "max_val": 3000.0
    },
    "Total_Protiens": {
        "label": "Total Proteins",
        "aliases": [
            r"total\s*protein[s]?",
            r"protein[s]?\s*[-–—:]?\s*total",
            r"serum\s*protein[s]?",
            r"s\.?\s*total\s*protein[s]?",
            r"\btp\b",
            r"proteins\s*total",
            r"total\s*serum\s*protein",
            r"protein\s*total"
        ],
        "unit": "g/dL",
        "normal_range": "6.0 - 8.3 g/dL",
        "min_val": 1.0,
        "max_val": 15.0
    },
    "Albumin": {
        "label": "Albumin",
        "aliases": [
            r"serum\s*albumin",
            r"s\.?\s*albumin",
            r"\balbumin\b",
            r"\balb\b",
            r"albumin\s*serum"
        ],
        "unit": "g/dL",
        "normal_range": "3.5 - 5.0 g/dL",
        "min_val": 0.5,
        "max_val": 8.0
    },
    "Albumin_and_Globulin_Ratio": {
        "label": "Albumin / Globulin Ratio",
        "aliases": [
            r"albumin\s*[\/:]\s*globulin\s*ratio",
            r"a\s*[\/:]\s*g\s*ratio",
            r"a\s*:\s*g\s*ratio",
            r"ag\s*ratio",
            r"albumin\s*globulin\s*ratio",
            r"a\/g\s*ratio",
            r"ratio\s*[\(]?\s*a[\/:]g\s*[\)]?"
        ],
        "unit": "ratio",
        "normal_range": "1.0 - 2.0",
        "min_val": 0.1,
        "max_val": 6.0
    }
}

# Keywords indicating a genuine medical / laboratory diagnostic report
LAB_KEYWORDS = [
    "liver", "hepatic", "lft", "bilirubin", "sgpt", "sgot", "alt", "ast",
    "alkaline phosphatase", "transaminase", "aminotransferase", "albumin",
    "globulin", "pathology", "biochemistry", "laboratory", "specimen",
    "serum", "diagnostic", "investigation", "reference range", "biological reference",
    "patient", "test", "result", "doctor", "dr.", "hospital", "clinic", "sample",
    "report", "health", "metropolis", "lal", "srl", "apollo", "thyrocare", "quest"
]

class OCRExtractorService:
    def extract_from_file_content(self, file_name: str, content: bytes) -> LabExtractionResponse:
        ext = os.path.splitext(file_name)[1].lower()
        extracted_text = ""

        # 1. Extract text according to file format
        if ext == ".pdf":
            extracted_text = self._extract_text_from_pdf(content)
        elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".webp"]:
            extracted_text = self._extract_text_from_image(content, ext)
        elif ext == ".txt":
            try:
                extracted_text = content.decode("utf-8", errors="ignore")
            except Exception:
                extracted_text = ""
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        # Clean text
        normalized_text = extracted_text.strip()

        # 2. STRICT VALIDATION: Check if this is an authentic LFT lab report
        # Check general medical / lab context
        matched_keywords = [
            kw for kw in LAB_KEYWORDS
            if re.search(r"\b" + re.escape(kw) + r"\b", normalized_text, re.IGNORECASE)
        ]

        # Extract values across all defined biomarkers
        extracted_fields: List[ExtractedLabValue] = []
        found_biomarkers_count = 0

        for field_key, meta in LAB_DEFINITIONS.items():
            val, conf, is_ambig = self._extract_biomarker_value(normalized_text, meta)
            
            if val is not None:
                found_biomarkers_count += 1
                extracted_fields.append(ExtractedLabValue(
                    field_key=field_key,
                    label=meta["label"],
                    extracted_value=val,
                    unit=meta["unit"],
                    confidence=conf,
                    is_ambiguous=is_ambig,
                    normal_range=meta["normal_range"]
                ))
            else:
                # Biomarker not found in report -> NEVER substitute fake defaults!
                extracted_fields.append(ExtractedLabValue(
                    field_key=field_key,
                    label=meta["label"],
                    extracted_value=None,
                    unit=meta["unit"],
                    confidence=0.0,
                    is_ambiguous=True,
                    normal_range=meta["normal_range"]
                ))

        # Check rejection threshold:
        # Rejects non-medical files (photos of people, bills, landscapes, random PDFs)
        # while accepting any authentic medical/diagnostic lab report (even single-panel or partial reports).
        if len(normalized_text) < 15 or found_biomarkers_count < 1 or (found_biomarkers_count == 1 and len(matched_keywords) == 0):
            raise ValueError(
                "Uploaded document does not appear to be an authentic lab or liver function test report. "
                "No clinical liver biomarkers (such as Bilirubin, ALT/SGPT, AST/SGOT, ALP, or Albumin) were detected. "
                "Please upload a clear medical laboratory report PDF or photo."
            )

        note = (
            f"Successfully identified {found_biomarkers_count} of 8 liver biomarkers from your document. "
            "Please review and verify the extracted values against your physical report before submitting."
        )

        return LabExtractionResponse(
            file_name=file_name,
            extracted_fields=extracted_fields,
            requires_user_confirmation=True,
            extraction_note=note
        )

    def _extract_text_from_pdf(self, content: bytes) -> str:
        """Extracts text and tables using pdfplumber with fallback to pypdf."""
        text_parts = []
        try:
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages:
                    # Extract page text
                    p_text = page.extract_text()
                    if p_text:
                        text_parts.append(p_text)
                    
                    # Extract tables if available
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            clean_row = [str(cell) for cell in row if cell is not None]
                            if clean_row:
                                text_parts.append("  ".join(clean_row))
        except Exception:
            pass

        # Fallback to pypdf if pdfplumber returned minimal text
        if sum(len(t) for t in text_parts) < 20:
            try:
                reader = pypdf.PdfReader(io.BytesIO(content))
                for page in reader.pages:
                    txt = page.extract_text()
                    if txt:
                        text_parts.append(txt)
            except Exception:
                pass

        return "\n".join(text_parts)

    def _extract_text_from_image(self, content: bytes, ext: str) -> str:
        """Extracts text from images using Windows Native Media OCR engine."""
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, f"ocr_input_{os.getpid()}{ext}")
        script_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "ml", "tests", "test_win_ocr.ps1")
        )

        try:
            with open(temp_file, "wb") as f:
                f.write(content)

            cmd = [
                "powershell",
                "-ExecutionPolicy", "Bypass",
                "-File", script_path,
                temp_file
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if res.returncode == 0 and res.stdout:
                return res.stdout
        except Exception as e:
            print(f"Image OCR execution error: {e}")
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass

        return ""

    def _extract_biomarker_value(
        self, text: str, meta: Dict[str, Any]
    ) -> Tuple[Optional[float], float, bool]:
        """
        Carefully extracts the patient's actual result value for a biomarker,
        avoiding reference ranges (e.g. 0.2 - 1.2) or date numbers.
        Supports both same-line and multi-line/table extractions from any lab layout.
        """
        lines = text.splitlines()
        min_v = meta["min_val"]
        max_v = meta["max_val"]

        for idx, line in enumerate(lines):
            line_str = line.strip()
            if not line_str:
                continue

            # Check if any alias matches in this line
            matched_alias = False
            alias_end_idx = 0
            for alias in meta["aliases"]:
                m = re.search(alias, line_str, re.IGNORECASE)
                if m:
                    matched_alias = True
                    alias_end_idx = m.end()
                    break

            if not matched_alias:
                continue

            # Look at text immediately following the matched alias
            remainder = line_str[alias_end_idx:]

            # Pattern 1: Same line - Strip out reference ranges like "0.2 - 1.2" or "10 - 40"
            cleaned_remainder = re.sub(r"\d+(\.\d+)?\s*[-–—to/]+\s*\d+(\.\d+)?", "", remainder)

            num_matches = re.findall(r"\b(\d+(?:\.\d+)?)\b", cleaned_remainder)
            for n_str in num_matches:
                try:
                    val = float(n_str)
                    if min_v <= val <= max_v:
                        return round(val, 2), 0.94, False
                except ValueError:
                    continue

            # Pattern 2: Same line - Fallback on original remainder
            all_nums = re.findall(r"\b(\d+(?:\.\d+)?)\b", remainder)
            for n_str in all_nums:
                try:
                    candidate = float(n_str)
                    if min_v <= candidate <= max_v:
                        return round(candidate, 2), 0.88, False
                except ValueError:
                    pass

            # Pattern 3: Multi-line table format (Test name on line idx, result on line idx+1)
            if idx + 1 < len(lines):
                next_line = lines[idx + 1].strip()
                # Ensure the next line isn't itself another biomarker's name
                is_other_marker = False
                for other_meta in LAB_DEFINITIONS.values():
                    for o_alias in other_meta["aliases"]:
                        if re.search(o_alias, next_line, re.IGNORECASE):
                            is_other_marker = True
                            break
                    if is_other_marker:
                        break

                if not is_other_marker and len(next_line) > 0:
                    cleaned_next = re.sub(r"\d+(\.\d+)?\s*[-–—to/]+\s*\d+(\.\d+)?", "", next_line)
                    next_nums = re.findall(r"\b(\d+(?:\.\d+)?)\b", cleaned_next) or re.findall(r"\b(\d+(?:\.\d+)?)\b", next_line)
                    for n_str in next_nums:
                        try:
                            candidate = float(n_str)
                            if min_v <= candidate <= max_v:
                                return round(candidate, 2), 0.85, False
                        except ValueError:
                            pass

        return None, 0.0, True

ocr_service = OCRExtractorService()
