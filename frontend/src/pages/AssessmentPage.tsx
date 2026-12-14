import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AssessmentWizard } from '../components/Wizard/AssessmentWizard';
import { AssessmentRequestPayload, AssessmentResponse } from '../types';
import { apiService } from '../services/api';
import { useLanguage } from '../i18n/LanguageContext';

export const AssessmentPage: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const { t, language } = useLanguage();

  const handleAssessmentSubmit = async (payload: AssessmentRequestPayload) => {
    setLoading(true);
    setError(null);
    try {
      const response: AssessmentResponse = await apiService.submitAssessment(payload);
      // Navigate to results page with response state
      navigate('/results', { state: { resultData: response } });
    } catch (err: any) {
      console.error("Assessment submission error:", err);
      setError(
        err.response?.data?.detail ||
        (language === 'hi'
          ? "मूल्यांकन प्रक्रिया में विफल। कृपया अपने इनपुट की जांच करें और पुनः प्रयास करें।"
          : "Failed to process assessment. Please check your inputs and try again.")
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-12 space-y-8">
      <div className="text-center max-w-2xl mx-auto space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">
          {language === 'hi' ? "रोगी जोखिम स्क्रीनिंग मूल्यांकन" : "Patient Risk Screening Assessment"}
        </h1>
        <p className="text-xs sm:text-sm text-slate-600">
          {language === 'hi'
            ? "व्याख्यात्मक शोध स्क्रीनिंग विश्लेषण प्राप्त करने के लिए अपनी जनसांख्यिकी और प्रयोगशाला परीक्षण मान दर्ज करें।"
            : "Enter your demographic information and laboratory test values to receive an explainable research screening analysis."}
        </p>
      </div>

      {error && (
        <div className="max-w-4xl mx-auto bg-rose-50 border border-rose-200 text-rose-800 p-4 rounded-xl text-xs font-semibold">
          {error}
        </div>
      )}

      {loading ? (
        <div className="max-w-4xl mx-auto bg-white p-12 rounded-2xl border border-slate-200 shadow-md text-center space-y-4">
          <div className="w-12 h-12 border-4 border-teal-700 border-t-transparent rounded-full animate-spin mx-auto" />
          <h3 className="font-bold text-slate-900 text-lg">
            {language === 'hi' ? "क्लिनिकल स्क्रीनिंग मॉडल का मूल्यांकन किया जा रहा है..." : "Evaluating Clinical Screening Model..."}
          </h3>
          <p className="text-xs text-slate-500">
            {language === 'hi'
              ? "10-फीचर ILPD क्लासिफायर पाइपलाइन चल रही है और SHAP व्याख्याएं तैयार की जा रही हैं।"
              : "Running 10-feature ILPD classifier pipeline and computing SHAP attributions in memory."}
          </p>
        </div>
      ) : (
        <AssessmentWizard onSubmit={handleAssessmentSubmit} />
      )}
    </div>
  );
};
