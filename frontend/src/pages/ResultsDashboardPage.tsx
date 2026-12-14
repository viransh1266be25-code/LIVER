import React, { useEffect } from 'react';
import { useLocation, Link, useNavigate } from 'react-router-dom';
import { ShieldAlert, ArrowLeft, Download, CheckCircle2, FileText, Sparkles, HeartHandshake, MessageSquare, AlertCircle } from 'lucide-react';
import { AssessmentResponse } from '../types';
import { RiskVisualizationCard } from '../components/RiskVisualizationCard';
import { ShapExplanationCard } from '../components/ShapExplanationCard';
import { EmergencyBanner } from '../components/EmergencyBanner';
import { useLanguage } from '../i18n/LanguageContext';

export const ResultsDashboardPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { t, language } = useLanguage();
  const resultData = location.state?.resultData as AssessmentResponse | undefined;

  // Sync active report into sessionStorage for Chatbot accessibility
  useEffect(() => {
    if (resultData) {
      try {
        const reportContext = {
          assessment_id: resultData.assessment_id,
          score: resultData.experimental_score,
          elevated_biomarkers: resultData.shap_explanations
            .filter((s) => s.impact_direction === 'increases_risk')
            .map((s) => `${s.display_name} (${s.value})`),
          normal_biomarkers: resultData.shap_explanations
            .filter((s) => s.impact_direction === 'decreases_risk')
            .map((s) => `${s.display_name} (${s.value})`),
          summary: resultData.qualified_risk_summary
        };
        sessionStorage.setItem('hepatocare_active_report', JSON.stringify(reportContext));
        // Dispatch custom event so Chatbot widget updates immediately
        window.dispatchEvent(new Event('hepatocare_report_updated'));
      } catch (e) {
        console.error('Failed to cache report context:', e);
      }
    }
  }, [resultData]);

  if (!resultData) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-20 text-center space-y-6">
        <div className="w-16 h-16 rounded-2xl bg-amber-100 text-amber-800 flex items-center justify-center mx-auto">
          <FileText className="w-8 h-8" />
        </div>
        <h2 className="text-2xl font-bold text-slate-900">{t.results.noResultsTitle}</h2>
        <p className="text-xs text-slate-600 leading-relaxed">
          {t.results.noResultsDesc}
        </p>
        <Link
          to="/assessment"
          className="inline-flex items-center gap-2 px-6 py-3 bg-teal-700 hover:bg-teal-800 text-white font-bold rounded-xl text-xs shadow-md transition-all"
        >
          <span>{t.results.startWizardBtn}</span>
        </Link>
      </div>
    );
  }

  const handlePrintDownload = () => {
    window.print();
  };

  const handleOpenChatForReport = () => {
    // Dispatch event to open chat widget and ask for report explanation
    window.dispatchEvent(new CustomEvent('hepatocare_open_chat', {
      detail: { query: language === 'hi' ? 'मेरी रिपोर्ट का सरल मतलब समझाइए' : 'Please explain my lab report simply' }
    }));
  };

  // Helper function to translate English next-steps to Hindi if backend returned English
  const translateNextStepToHindi = (stepText: string): string => {
    if (stepText.includes('Prioritized Specialist Consultation')) {
      return 'प्राथमिकता आधारित विशेषज्ञ परामर्श: संपूर्ण चिकित्सकीय मूल्यांकन के लिए 1 से 2 सप्ताह के भीतर किसी गैस्ट्रोएंटेरोलॉजिस्ट या हेपेटोलॉजिस्ट (लिवर रोग विशेषज्ञ) से परामर्श लें।';
    }
    if (stepText.includes('Diagnostic Imaging & Serology')) {
      return 'डायग्नोस्टिक इमेजिंग एवं सीरोलॉजी: लिवर ऊतक संरचना की स्थिति जानने के लिए अपने चिकित्सक से पेट के अल्ट्रासाउंड या फाइब्रोस्कैन (FibroScan), और वायरल हेपेटाइटिस (HBsAg, Anti-HCV) जांच की सलाह लें।';
    }
    if (stepText.includes('Acute Transaminase Alert')) {
      return stepText
        .replace('Acute Transaminase Alert:', 'एक्यूट ट्रांसएमिनेस चेतावनी:')
        .replace('is significantly elevated. Discuss with your doctor whether recent medications, viral infections, or intense stressors could be contributing.', 'काफी बढ़ा हुआ है। अपने डॉक्टर से चर्चा करें कि क्या हालिया दवाएं, वायरल संक्रमण या शारीरिक तनाव इसका कारण हो सकते हैं।');
    }
    if (stepText.includes('Biliary & Jaundice Evaluation')) {
      return stepText
        .replace('Biliary & Jaundice Evaluation:', 'पित्त एवं पीलिया मूल्यांकन:')
        .replace('is notably high. Have your doctor check for biliary obstruction, hemolysis, or cholestatic liver conditions.', 'अधिक है। अपने डॉक्टर से पित्त नलिका में रुकावट या कोलेस्टैटिक स्थितियों की जांच करवाएं।');
    }
    if (stepText.includes('Strict Liver Protection')) {
      return 'सख्त लिवर सुरक्षा: शराब (Alcohol) का पूरी तरह त्याग करें, बिना डॉक्टर की पर्ची के पेनकिलर (NSAIDs) या अधिक पैरासिटामोल न लें, और असत्यापित सप्लीमेंट्स से बचें।';
    }
    if (stepText.includes('Primary Care Consultation')) {
      return 'प्राथमिक चिकित्सक परामर्श: इन विशिष्ट लिवर रिपोर्ट परिणामों की समीक्षा के लिए 2 से 4 सप्ताह के भीतर अपने सामान्य चिकित्सक से मिलें।';
    }
    if (stepText.includes('Repeat LFT in 4 to 6 Weeks')) {
      return '4 से 6 सप्ताह में दोबारा LFT कराएं: हालिया संक्रमण, दवाइयों या भारी व्यायाम के कारण लिवर एंजाइम अस्थायी रूप से बढ़ सकते हैं। दोबारा जांच से स्पष्ट होगा कि मान सामान्य हो रहे हैं या नहीं।';
    }
    if (stepText.includes('Metabolic & Lifestyle Assessment')) {
      return 'मेटाबॉलिक और जीवनशैली समीक्षा: अपने ब्लड शुगर, HbA1c, लिपिड प्रोफाइल और वजन की समीक्षा करें और लिवर-अनुकूल आहार के साथ नियमित 30 मिनट टहलना शुरू करें।';
    }
    if (stepText.includes('Medication Review')) {
      return 'दवाओं की समीक्षा: अपनी सभी नियमित दवाएं, पेनकिलर और चूर्ण/सप्लीमेंट्स अपने डॉक्टर को दिखाएं ताकि किसी दवा से लिवर पर दबाव न पड़ रहा हो।';
    }
    if (stepText.includes('Routine Annual Screening')) {
      return 'नियमित वार्षिक स्वास्थ्य जांच: अपने डॉक्टर के साथ हर साल नियमित प्रिवेंटिव हेल्थ चेकअप और मानक LFT जांच जारी रखें।';
    }
    if (stepText.includes('Preventive Liver Care')) {
      return 'सुरक्षात्मक लिवर देखभाल: पर्याप्त पानी पिएं, हरी सब्जियां, फल और साबुत अनाज खाएं, नियमित व्यायाम करें और शराब से बचें।';
    }
    if (stepText.includes('Symptom Vigilance')) {
      return 'लक्षण सतर्कता: यदि कभी भी असामान्य थकान, गहरे रंग का पेशाब, या पेट में दर्द महसूस हो तो तुरंत डॉक्टर से मिलें।';
    }
    return stepText;
  };

  // Determine steps to display in Hindi or English
  const stepsToDisplay = language === 'hi'
    ? (resultData.next_steps_guidance_hi && resultData.next_steps_guidance_hi.length > 0)
      ? resultData.next_steps_guidance_hi
      : resultData.next_steps_guidance.map(translateNextStepToHindi)
    : resultData.next_steps_guidance;

  // Patient Easy Explainer Data
  const easyExplanation = resultData.easy_patient_explanation;

  return (
    <div className="max-w-6xl mx-auto px-4 py-12 space-y-8 print:p-0">
      {/* Top Action Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 print:hidden">
        <button
          onClick={() => navigate('/assessment')}
          className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold rounded-xl text-xs transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>{t.results.startNew}</span>
        </button>

        <div className="flex items-center gap-3">
          <button
            onClick={handleOpenChatForReport}
            className="flex items-center gap-2 px-4 py-2 bg-teal-50 hover:bg-teal-100 text-teal-800 border border-teal-200 font-bold rounded-xl text-xs shadow-xs transition-colors"
          >
            <MessageSquare className="w-4 h-4 text-teal-700" />
            <span>{t.results.askBotAboutReport}</span>
          </button>

          <button
            onClick={handlePrintDownload}
            className="flex items-center gap-2 px-4 py-2 bg-teal-700 hover:bg-teal-800 text-white font-bold rounded-xl text-xs shadow transition-colors"
          >
            <Download className="w-4 h-4" />
            <span>{t.results.printPdf}</span>
          </button>
        </div>
      </div>

      {/* Emergency Alert Banner if triggered */}
      {resultData.is_emergency && (
        <EmergencyBanner message={language === 'hi' ? resultData.emergency_warning_hi : resultData.emergency_warning} />
      )}

      {/* Main Qualified Risk Meter */}
      <RiskVisualizationCard data={resultData} />

      {/* EASY PATIENT REPORT EXPLAINER CARD (Plain Language Breakdown) */}
      <div className="bg-gradient-to-br from-teal-900 via-slate-900 to-slate-900 text-white rounded-3xl p-6 md:p-8 shadow-xl border border-teal-800/40 space-y-6">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-3 pb-4 border-b border-teal-800/50">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-teal-600/30 border border-teal-400/40 flex items-center justify-center text-teal-300">
              <Sparkles className="w-6 h-6" />
            </div>
            <div>
              <h3 className="text-xl font-extrabold tracking-tight">
                {language === 'hi' ? t.results.plainExplanationTitle : 'What Your Lab Report Actually Means'}
              </h3>
              <p className="text-xs text-slate-300 mt-0.5">
                {language === 'hi' ? t.results.plainExplanationSubtitle : 'Clear, simple explanation designed for patients and family members.'}
              </p>
            </div>
          </div>

          <button
            onClick={handleOpenChatForReport}
            className="px-4 py-2 bg-teal-600 hover:bg-teal-500 text-white rounded-xl text-xs font-bold transition-all shadow-md flex items-center gap-2 shrink-0"
          >
            <MessageSquare className="w-4 h-4" />
            <span>{t.results.askBotAboutReport}</span>
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Healthy / Normal Summary Box */}
          <div className="bg-emerald-950/40 border border-emerald-500/30 rounded-2xl p-5 space-y-2">
            <div className="flex items-center gap-2 text-emerald-400 font-bold text-sm">
              <CheckCircle2 className="w-4 h-4" />
              <span>{t.results.healthyTitle}</span>
            </div>
            <p className="text-xs text-emerald-100/90 leading-relaxed font-medium">
              {language === 'hi'
                ? (easyExplanation?.normal_summary_hi || "प्रोटीन और एल्ब्यूमिन जैसे मूलभूत पैरामीटर सामान्य हैं, जो यह दर्शाते हैं कि लिवर की संश्लेषण क्षमता बरकरार है।")
                : (easyExplanation?.normal_summary_en || "Key structural and synthetic proteins (Albumin, Total Protein) are intact, showing functional reserve.")}
            </p>
          </div>

          {/* Attention Needed Summary Box */}
          <div className="bg-rose-950/40 border border-rose-500/30 rounded-2xl p-5 space-y-2">
            <div className="flex items-center gap-2 text-rose-400 font-bold text-sm">
              <AlertCircle className="w-4 h-4" />
              <span>{t.results.attentionTitle}</span>
            </div>
            <p className="text-xs text-rose-100/90 leading-relaxed font-medium">
              {language === 'hi'
                ? (easyExplanation?.attention_summary_hi || "कुछ लिवर एंजाइम (जैसे ALT/SGPT या बिलिरुबिन) बढ़े हुए हैं, जो लिवर कोशिकाओं पर तनाव या सूजन को इंगित करते हैं।")
                : (easyExplanation?.attention_summary_en || "Enzyme elevations (such as ALT/SGPT or Bilirubin) indicate cellular stress or inflammation on hepatocytes.")}
            </p>
          </div>
        </div>

        {/* In Plain Words Box */}
        <div className="bg-slate-800/80 rounded-2xl p-5 border border-slate-700/60 space-y-2">
          <div className="flex items-center gap-2 text-amber-300 font-bold text-sm">
            <HeartHandshake className="w-4 h-4" />
            <span>{t.results.whatThisMeansTitle}</span>
          </div>
          <p className="text-xs text-slate-200 leading-relaxed font-medium">
            {language === 'hi'
              ? (easyExplanation?.plain_meaning_hi || "लिवर एंजाइम को एक 'अलार्म' की तरह समझें। जब लिवर की कोशिकाओं पर फैटी लिवर, संक्रमण, शराब या किसी दवा का दबाव पड़ता है, तो ये एंजाइम खून में रिसने लगते हैं। घबराने की कोई बात नहीं है—यह केवल एक शुरुआती चेतावनी है। अपने डॉक्टर से मिलें, तली चीजें और शराब बंद करें, और 4 हफ्ते बाद दोबारा जांच कराएं।")
              : (easyExplanation?.plain_meaning_en || "Think of liver enzymes (ALT, AST) like smoke alarms. When liver cells experience swelling or stress (from excess fat, viral illness, or medications), these enzymes leak into the bloodstream. Don't panic—this is an early heads-up to consult your doctor, improve your diet, and re-test in 4 weeks.")}
          </p>
        </div>
      </div>

      {/* SHAP Feature Contribution Card */}
      <ShapExplanationCard explanations={resultData.shap_explanations} />

      {/* Patient Next Steps Guidance (100% Fully Translated in Hindi) */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-md p-6 space-y-4">
        <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
          <span>{t.results.nextStepsTitle}</span>
        </h3>
        <ul className="space-y-2.5 text-xs text-slate-700">
          {stepsToDisplay.map((step, idx) => (
            <li key={idx} className="flex items-start gap-3 bg-slate-50 p-4 rounded-xl border border-slate-200">
              <span className="w-5 h-5 rounded-full bg-teal-700 text-white font-bold flex items-center justify-center shrink-0 text-[10px] mt-0.5">
                {idx + 1}
              </span>
              <span className="leading-relaxed font-medium text-slate-800 text-xs sm:text-sm">{step}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
