import React, { useState } from 'react';
import {
  CheckCircle2, AlertTriangle, Edit3, ShieldCheck, ArrowRight,
  XCircle, TrendingUp, TrendingDown, Check, ArrowUpRight, ArrowDownRight, Plus, Minus
} from 'lucide-react';
import { ExtractedLabValue, MLClinicalFeatures } from '../types';
import { useLanguage } from '../i18n/LanguageContext';

interface OCRVerificationTableProps {
  extractedFields: ExtractedLabValue[];
  fileName: string;
  onConfirm: (confirmedFeatures: MLClinicalFeatures) => void;
}

interface RangeSpec {
  min: number;
  max: number;
  unit: string;
}

const REFERENCE_RANGES: Record<string, RangeSpec> = {
  Total_Bilirubin: { min: 0.3, max: 1.2, unit: 'mg/dL' },
  Direct_Bilirubin: { min: 0.0, max: 0.4, unit: 'mg/dL' },
  Alkaline_Phosphotase: { min: 44, max: 147, unit: 'U/L' },
  Alamine_Aminotransferase: { min: 7, max: 56, unit: 'U/L' },
  Aspartate_Aminotransferase: { min: 10, max: 40, unit: 'U/L' },
  Total_Protiens: { min: 6.0, max: 8.3, unit: 'g/dL' },
  Albumin: { min: 3.5, max: 5.0, unit: 'g/dL' },
  Albumin_and_Globulin_Ratio: { min: 1.0, max: 2.0, unit: 'ratio' },
};

export const OCRVerificationTable: React.FC<OCRVerificationTableProps> = ({
  extractedFields,
  fileName,
  onConfirm
}) => {
  const { t, language } = useLanguage();

  // Store values strictly from report extraction without dummy defaults
  const [fields, setFields] = useState<Record<string, number | ''>>(() => {
    const initial: Record<string, number | ''> = {
      Total_Bilirubin: '',
      Direct_Bilirubin: '',
      Alkaline_Phosphotase: '',
      Alamine_Aminotransferase: '',
      Aspartate_Aminotransferase: '',
      Total_Protiens: '',
      Albumin: '',
      Albumin_and_Globulin_Ratio: ''
    };
    extractedFields.forEach((item) => {
      if (item.extracted_value !== undefined && item.extracted_value !== null) {
        initial[item.field_key] = item.extracted_value;
      }
    });
    return initial;
  });

  // Track which fields have been manually adjusted
  const [modifiedKeys, setModifiedKeys] = useState<Record<string, boolean>>({});

  const [gender, setGender] = useState<'Male' | 'Female'>('Male');
  const [age, setAge] = useState<number>(45);
  const [validationError, setValidationError] = useState<string | null>(null);

  const handleChange = (key: string, val: string) => {
    setValidationError(null);
    setModifiedKeys((prev) => ({ ...prev, [key]: true }));
    if (val === '') {
      setFields((prev) => ({ ...prev, [key]: '' }));
      return;
    }
    const num = parseFloat(val);
    if (!isNaN(num)) {
      setFields((prev) => ({ ...prev, [key]: num }));
    }
  };

  const handleStep = (key: string, delta: number) => {
    setValidationError(null);
    setModifiedKeys((prev) => ({ ...prev, [key]: true }));
    setFields((prev) => {
      const current = typeof prev[key] === 'number' ? (prev[key] as number) : 0;
      const isDecimal = (key.includes('Bilirubin') || key.includes('Albumin') || key.includes('Ratio'));
      const stepSize = isDecimal ? 0.1 : 1.0;
      const updated = isDecimal
        ? Math.max(0, Math.round((current + delta * stepSize) * 10) / 10)
        : Math.max(0, Math.round(current + delta * stepSize));
      return { ...prev, [key]: updated };
    });
  };

  const handleConfirmSubmission = () => {
    setValidationError(null);
    const missing = Object.entries(fields).filter(
      ([_, val]) => val === '' || val === null || isNaN(val as number)
    );

    if (missing.length > 0) {
      setValidationError(
        language === 'hi'
          ? `कृपया आगे बढ़ने से पहले सभी 8 मापदंडों के मान दर्ज करें (${missing.length} छूटे हुए हैं)`
          : `Please provide values for all 8 clinical parameters before proceeding. (${missing.length} parameter(s) missing)`
      );
      return;
    }

    const confirmedPayload: MLClinicalFeatures = {
      Age: Number(age),
      Gender: gender,
      Total_Bilirubin: Number(fields.Total_Bilirubin),
      Direct_Bilirubin: Number(fields.Direct_Bilirubin),
      Alkaline_Phosphotase: Number(fields.Alkaline_Phosphotase),
      Alamine_Aminotransferase: Number(fields.Alamine_Aminotransferase),
      Aspartate_Aminotransferase: Number(fields.Aspartate_Aminotransferase),
      Total_Protiens: Number(fields.Total_Protiens),
      Albumin: Number(fields.Albumin),
      Albumin_and_Globulin_Ratio: Number(fields.Albumin_and_Globulin_Ratio)
    };
    onConfirm(confirmedPayload);
  };

  const detectedCount = extractedFields.filter((f) => f.extracted_value !== null && f.extracted_value !== undefined).length;

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-md overflow-hidden">
      {/* Table Header */}
      <div className="bg-slate-900 text-white p-5 flex flex-col md:flex-row justify-between items-start md:items-center gap-3">
        <div>
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-teal-400" />
            <h3 className="font-bold text-lg">{t.ocr.title}</h3>
          </div>
          <p className="text-xs text-slate-300 mt-1">
            File: <span className="font-semibold text-teal-300">{fileName}</span> • {detectedCount} of 8 biomarkers extracted
          </p>
        </div>
        <span className="px-3 py-1 bg-amber-500/20 text-amber-300 border border-amber-400/40 rounded-full text-xs font-semibold">
          {t.ocr.reviewBadge}
        </span>
      </div>

      <div className="p-6 space-y-6">
        {/* Authentic Guarantee Banner */}
        <div className="bg-teal-50 border border-teal-200 rounded-xl p-4 text-xs text-teal-900 flex items-start gap-3">
          <ShieldCheck className="w-5 h-5 text-teal-700 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">{t.ocr.authenticTitle}</p>
            <p className="text-teal-800 mt-0.5 leading-relaxed">
              {t.ocr.authenticDesc}
            </p>
          </div>
        </div>

        {validationError && (
          <div className="bg-rose-50 border border-rose-200 text-rose-800 p-4 rounded-xl text-xs font-semibold flex items-center gap-2">
            <XCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{validationError}</span>
          </div>
        )}

        {/* Basic Demographics */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-4 bg-slate-50 rounded-xl border border-slate-200">
          <div>
            <label htmlFor="ocr-patient-age" className="block text-xs font-semibold text-slate-700 mb-1">
              {t.ocr.patientAge} <span className="text-rose-500">*</span>
            </label>
            <input
              id="ocr-patient-age"
              type="number"
              value={age}
              onChange={(e) => setAge(Number(e.target.value))}
              min={1}
              max={120}
              className="w-full px-3 py-2 bg-white border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
            />
          </div>
          <div>
            <label htmlFor="ocr-patient-gender" className="block text-xs font-semibold text-slate-700 mb-1">
              {t.ocr.patientGender} <span className="text-rose-500">*</span>
            </label>
            <select
              id="ocr-patient-gender"
              value={gender}
              onChange={(e) => setGender(e.target.value as 'Male' | 'Female')}
              className="w-full px-3 py-2 bg-white border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
            >
              <option value="Male">{t.ocr.male}</option>
              <option value="Female">{t.ocr.female}</option>
            </select>
          </div>
        </div>

        {/* Extracted LFT Grid with Interactive Status & Danger Warning */}
        <div className="overflow-x-auto border border-slate-200 rounded-xl">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-100 text-slate-700 text-xs uppercase font-semibold border-b border-slate-200">
                <th className="py-3 px-4">{t.ocr.colParam}</th>
                <th className="py-3 px-4 min-w-[170px]">{t.ocr.colVal}</th>
                <th className="py-3 px-4">{t.ocr.colUnit}</th>
                <th className="py-3 px-4">{t.ocr.colRange}</th>
                <th className="py-3 px-4 min-w-[220px]">{t.ocr.colStatus}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 text-sm">
              {extractedFields.map((field) => {
                const currentVal = fields[field.field_key];
                const isExtracted = field.extracted_value !== null && field.extracted_value !== undefined;
                const isModified = modifiedKeys[field.field_key] || false;
                const ref = REFERENCE_RANGES[field.field_key];

                const hasNum = typeof currentVal === 'number' && !isNaN(currentVal);
                const isHigh = hasNum && ref && currentVal > (ref.max + 0.001);
                const isLow = hasNum && ref && currentVal < (ref.min - 0.001);
                const isNormal = hasNum && ref && !isHigh && !isLow;

                // Dynamic Input Border & Background based on current value
                let inputStyle = 'border-slate-300 text-slate-900 bg-white';
                if (!hasNum) {
                  inputStyle = 'border-amber-300 text-amber-900 bg-amber-50/50';
                } else if (isHigh) {
                  inputStyle = 'border-rose-400 bg-rose-50/50 text-rose-950 font-bold focus:ring-rose-500';
                } else if (isLow) {
                  inputStyle = 'border-amber-400 bg-amber-50/50 text-amber-950 font-bold focus:ring-amber-500';
                } else if (isNormal) {
                  inputStyle = 'border-emerald-400 bg-emerald-50/30 text-emerald-950 font-bold focus:ring-emerald-500';
                }

                return (
                  <tr
                    key={field.field_key}
                    className={`transition-colors ${
                      isHigh
                        ? 'bg-rose-50/30 hover:bg-rose-50/50'
                        : isLow
                        ? 'bg-amber-50/30 hover:bg-amber-50/50'
                        : isExtracted
                        ? 'hover:bg-slate-50/80'
                        : 'bg-slate-50/50 hover:bg-slate-100/50'
                    }`}
                  >
                    <td className="py-3 px-4 font-medium text-slate-900">
                      <div className="font-semibold">{field.label}</div>
                      <div className="text-[10px] text-slate-400 font-mono">{field.field_key}</div>
                    </td>

                    {/* Interactive Input with Quick Stepper Buttons (+ / -) */}
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-1.5 max-w-[170px]">
                        <button
                          type="button"
                          onClick={() => handleStep(field.field_key, -1)}
                          title="Decrease value"
                          className="w-7 h-7 flex items-center justify-center rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition-colors shrink-0"
                        >
                          <Minus className="w-3.5 h-3.5" />
                        </button>

                        <div className="relative flex-1">
                          <input
                            type="number"
                            step={(field.field_key.includes('Bilirubin') || field.field_key.includes('Albumin') || field.field_key.includes('Ratio')) ? "0.1" : "1"}
                            placeholder={t.ocr.editValuePlaceholder}
                            value={currentVal}
                            onChange={(e) => handleChange(field.field_key, e.target.value)}
                            className={`w-full px-2.5 py-1.5 border rounded-lg text-sm text-center focus:ring-2 focus:outline-none transition-all ${inputStyle}`}
                          />
                        </div>

                        <button
                          type="button"
                          onClick={() => handleStep(field.field_key, 1)}
                          title="Increase value"
                          className="w-7 h-7 flex items-center justify-center rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition-colors shrink-0"
                        >
                          <Plus className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>

                    <td className="py-3 px-4 text-slate-600 text-xs font-semibold">
                      {field.unit}
                    </td>

                    <td className="py-3 px-4 text-xs font-mono text-slate-600">
                      {field.normal_range}
                    </td>

                    {/* Real-time Dynamic Status Sign: High/Danger ⚠️, Low 🔻, Normal ✅ + Origin */}
                    <td className="py-3 px-4">
                      <div className="space-y-1.5">
                        {/* Dynamic Clinical Range Status Badge */}
                        {!hasNum ? (
                          <span className="inline-flex items-center gap-1 text-amber-800 bg-amber-100 px-2 py-0.5 rounded-md text-[11px] font-semibold border border-amber-300">
                            <AlertTriangle className="w-3 h-3 text-amber-600" />
                            {t.ocr.missingReport}
                          </span>
                        ) : isHigh ? (
                          <span className="inline-flex items-center gap-1 text-rose-800 bg-rose-100 px-2.5 py-1 rounded-md text-xs font-bold border border-rose-300 shadow-sm animate-pulse-subtle">
                            <AlertTriangle className="w-3.5 h-3.5 text-rose-600 shrink-0" />
                            <span>{t.ocr.dangerHigh}</span>
                            <span className="text-[10px] font-mono text-rose-700 ml-1">
                              (+{(currentVal - ref.max).toFixed(1)})
                            </span>
                          </span>
                        ) : isLow ? (
                          <span className="inline-flex items-center gap-1 text-amber-800 bg-amber-100 px-2.5 py-1 rounded-md text-xs font-semibold border border-amber-300">
                            <ArrowDownRight className="w-3.5 h-3.5 text-amber-700 shrink-0" />
                            <span>{t.ocr.dangerLow}</span>
                            <span className="text-[10px] font-mono text-amber-700 ml-1">
                              (-{(ref.min - currentVal).toFixed(1)})
                            </span>
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-emerald-800 bg-emerald-100 px-2.5 py-1 rounded-md text-xs font-semibold border border-emerald-300">
                            <Check className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                            <span>{t.ocr.normalOptimal}</span>
                          </span>
                        )}

                        {/* Extraction Source Pill */}
                        <div className="text-[10px] text-slate-500 flex items-center gap-1">
                          {isExtracted ? (
                            <span className="text-teal-700 font-medium">
                              • {t.ocr.extractedFromReport} ({Math.round(field.confidence * 100)}%)
                            </span>
                          ) : (
                            <span className="text-slate-500">
                              • {isModified ? t.ocr.manualEdited : t.ocr.missingReport}
                            </span>
                          )}
                        </div>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Confirmation Button */}
        <div className="pt-4 flex flex-col sm:flex-row justify-between items-center gap-3">
          <p className="text-xs text-slate-500">
            {t.ocr.confirmSubtext}
          </p>
          <button
            onClick={handleConfirmSubmission}
            className="flex items-center gap-2 px-6 py-3 bg-teal-700 hover:bg-teal-800 text-white font-bold rounded-xl shadow-lg hover:shadow-xl transition-all text-sm shrink-0"
          >
            <span>{t.ocr.confirmBtn}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
