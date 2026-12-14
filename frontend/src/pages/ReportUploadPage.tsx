import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Upload, FileText, CheckCircle, AlertTriangle, ShieldCheck, XCircle, ArrowLeft } from 'lucide-react';
import { OCRVerificationTable } from '../components/OCRVerificationTable';
import { LabExtractionResponse, MLClinicalFeatures, AssessmentResponse } from '../types';
import { apiService } from '../services/api';
import { useLanguage } from '../i18n/LanguageContext';

export const ReportUploadPage: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [extractionResult, setExtractionResult] = useState<LabExtractionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const { t, language } = useLanguage();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setError(null);
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiService.uploadLabReport(file);
      setExtractionResult(res);
    } catch (err: any) {
      console.error("Upload error:", err);
      const detail = err.response?.data?.detail;
      setError(
        typeof detail === 'string'
          ? detail
          : language === 'hi'
          ? "दस्तावेज़ को पढ़ने में विफल। कृपया सुनिश्चित करें कि आप एक स्पष्ट और प्रामाणिक लिवर फंक्शन टेस्ट (LFT) रिपोर्ट अपलोड कर रहे हैं।"
          : "Failed to parse document. Please ensure you upload a clear, authentic Liver Function Test (LFT) report."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleConfirmedSubmission = async (confirmedFeatures: MLClinicalFeatures) => {
    setLoading(true);
    try {
      const response: AssessmentResponse = await apiService.submitAssessment({
        clinical_features: confirmedFeatures,
        consent_given: true
      });
      navigate('/results', { state: { resultData: response } });
    } catch (err: any) {
      console.error("Inference submission error:", err);
      setError(
        language === 'hi'
          ? "सत्यापित मानों पर स्क्रीनिंग मॉडल चलाने में त्रुटि हुई।"
          : "Failed to run screening model on confirmed features."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setExtractionResult(null);
    setError(null);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12 space-y-8">
      <div className="text-center max-w-2xl mx-auto space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">{t.upload.title}</h1>
        <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
          {t.upload.subtitle}
        </p>
      </div>

      {error && (
        <div className="bg-rose-50 border-2 border-rose-300 text-rose-900 p-5 rounded-2xl shadow-sm space-y-3">
          <div className="flex items-start gap-3">
            <XCircle className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <h4 className="font-bold text-sm text-rose-950">{t.upload.invalidDocTitle}</h4>
              <p className="text-xs text-rose-800 leading-relaxed font-medium">
                {error}
              </p>
            </div>
          </div>
          <div className="flex flex-wrap gap-3 pt-1 border-t border-rose-200">
            <button
              onClick={handleReset}
              className="px-4 py-1.5 bg-rose-700 hover:bg-rose-800 text-white rounded-lg text-xs font-bold transition-colors"
            >
              {t.upload.backBtn}
            </button>
            <Link
              to="/assessment"
              className="px-4 py-1.5 bg-white hover:bg-rose-100 text-rose-900 border border-rose-300 rounded-lg text-xs font-semibold transition-colors"
            >
              {language === 'hi' ? "मान मैन्युअल दर्ज करें" : "Enter Values Manually Instead"}
            </Link>
          </div>
        </div>
      )}

      {!extractionResult ? (
        <div className="bg-white p-8 rounded-2xl border border-slate-200 shadow-md space-y-6">
          <div className="border-2 border-dashed border-slate-300 rounded-2xl p-8 text-center space-y-4 hover:border-teal-500 transition-colors bg-slate-50/50">
            <div className="w-14 h-14 rounded-2xl bg-teal-100 text-teal-700 flex items-center justify-center mx-auto">
              <Upload className="w-7 h-7" />
            </div>
            <div>
              <p className="font-bold text-slate-900 text-sm">{t.upload.dropzoneTitle}</p>
              <p className="text-xs text-slate-500 mt-1">{t.upload.dropzoneSubtitle}</p>
            </div>
            <input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,.txt"
              onChange={handleFileChange}
              className="block w-full text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-teal-700 file:text-white hover:file:bg-teal-800 cursor-pointer"
            />
            {file && (
              <p className="text-xs font-semibold text-teal-700 pt-1">
                Selected: {file.name} ({(file.size / 1024).toFixed(1)} KB)
              </p>
            )}
          </div>

          <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 text-xs text-slate-600 space-y-1">
            <p className="font-semibold text-slate-800">📋 {t.upload.authenticGuaranteeTitle}:</p>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              {t.upload.authenticGuaranteeDesc}
            </p>
          </div>

          <div className="flex justify-between items-center pt-2">
            <Link
              to="/assessment"
              className="text-xs font-semibold text-slate-600 hover:text-teal-700"
            >
              {language === 'hi' ? "← रिपोर्ट नहीं है? सीधे मान दर्ज करें" : "← Don't have a report? Enter values manually"}
            </Link>

            <button
              onClick={handleUpload}
              disabled={!file || loading}
              className={`px-6 py-3 font-bold rounded-xl text-xs text-white shadow-md transition-all ${
                file && !loading ? 'bg-teal-700 hover:bg-teal-800' : 'bg-slate-400 cursor-not-allowed'
              }`}
            >
              {loading ? t.upload.parsing : t.upload.analyzeBtn}
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="flex justify-between items-center">
            <button
              onClick={handleReset}
              className="flex items-center gap-1.5 text-xs text-slate-600 hover:text-slate-900 font-semibold bg-slate-100 hover:bg-slate-200 px-3.5 py-1.5 rounded-lg transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>{t.upload.backBtn}</span>
            </button>
          </div>

          <OCRVerificationTable
            extractedFields={extractionResult.extracted_fields}
            fileName={extractionResult.file_name}
            onConfirm={handleConfirmedSubmission}
          />
        </div>
      )}
    </div>
  );
};
