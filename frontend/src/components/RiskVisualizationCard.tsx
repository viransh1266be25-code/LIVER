import React from 'react';
import { ShieldCheck, Info, AlertCircle, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { AssessmentResponse } from '../types';
import { useLanguage } from '../i18n/LanguageContext';

interface RiskVisualizationCardProps {
  data: AssessmentResponse;
}

export const RiskVisualizationCard: React.FC<RiskVisualizationCardProps> = ({ data }) => {
  const { t, language } = useLanguage();
  const scorePercent = Math.round(data.experimental_score * 100);
  const clampedPercent = Math.min(Math.max(scorePercent, 5), 100);

  const isElevated = data.experimental_score >= 0.65;
  const isModerate = data.experimental_score >= 0.40 && data.experimental_score < 0.65;

  const gradientBg = isElevated
    ? 'linear-gradient(90deg, #f59e0b 0%, #e11d48 100%)'
    : isModerate
    ? 'linear-gradient(90deg, #0d9488 0%, #f59e0b 100%)'
    : 'linear-gradient(90deg, #10b981 0%, #0d9488 100%)';

  const badgeColorClass = isElevated
    ? 'bg-rose-100 text-rose-800 border-rose-300'
    : isModerate
    ? 'bg-amber-100 text-amber-800 border-amber-300'
    : 'bg-emerald-100 text-emerald-800 border-emerald-300';

  const affinityStatusLabel = isElevated
    ? t.results.elevatedAffinity
    : isModerate
    ? t.results.moderateAffinity
    : t.results.lowerAffinity;

  const summaryText = language === 'hi'
    ? (data.qualified_risk_summary_hi || (
        data.experimental_score >= 0.65
          ? `उच्च प्रायोगिक स्क्रीनिंग स्कोर (${data.experimental_score.toFixed(4)}): आपकी रिपोर्ट के मान UCI ILPD शोध समूह में लिवर विकार वाले मामलों के काफी समान हैं। शीघ्र चिकित्सकीय परामर्श की सिफारिश की जाती है।`
          : data.experimental_score >= 0.40
          ? `मध्यम प्रायोगिक स्क्रीनिंग स्कोर (${data.experimental_score.toFixed(4)}): आपकी रिपोर्ट के मान ILPD डेटासेट के बॉर्डरलाइन क्षेत्र में आते हैं। सक्रिय चिकित्सकीय निगरानी की सलाह दी जाती है।`
          : `कम प्रायोगिक स्क्रीनिंग स्कोर (${data.experimental_score.toFixed(4)}): आपकी रिपोर्ट के मान गैर-रोग बेसलाइन के करीब हैं। वर्तमान में कोई उच्च जोखिम वाला पैटर्न नहीं मिला है।`
      ))
    : data.qualified_risk_summary;

  const calibText = language === 'hi'
    ? (data.calibration_notice_hi || "मॉडल आउटपुट ILPD डेटा पर सांख्यिकीय समानता दर्शाता है, व्यक्तिगत चिकित्सा निश्चितता नहीं।")
    : data.calibration_notice;

  const uncertText = language === 'hi'
    ? (data.uncertainty_notice_hi || "डेटासेट आकार (N=583) सांख्यिकीय भिन्नता पैदा करता है। परिणामों को डॉक्टर की देखरेख में समझें।")
    : data.uncertainty_notice;

  const disclaimersList = language === 'hi'
    ? (data.disclaimers_hi || [
        "हेपाटोकेयर एआई एक शैक्षिक अनुसंधान प्रोटोटाइप है और कोई नैदानिक उपकरण नहीं है।",
        "यह परिणाम UCI इंडियन लिवर पेशेंट डेटासेट के 583 रिकॉर्ड्स के सांख्यिकीय मिलान को दर्शाते हैं।",
        "यह मॉडल विशिष्ट बीमारियों (जैसे MASLD, हेपेटाइटिस, सिरोसिस, कैंसर) का सीधा निदान नहीं करता है।",
        "केवल एक योग्य चिकित्सक ही मेडिकल रिपोर्ट की व्याख्या कर सकते हैं और दवा/उपचार लिख सकते हैं।"
      ])
    : data.disclaimers;

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-md p-6 space-y-6">
      {/* Top Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold uppercase tracking-wider text-teal-700 bg-teal-50 px-2.5 py-1 rounded-md border border-teal-200">
              {t.results.expModelResult}
            </span>
            <span className={`text-xs font-bold px-2.5 py-1 rounded-md border ${badgeColorClass}`}>
              {affinityStatusLabel}
            </span>
          </div>
          <h2 className="text-xl font-bold text-slate-900 mt-2">
            {t.results.cardTitle}
          </h2>
          <p className="text-xs text-slate-500">
            {t.results.assessmentId}: <span className="font-mono font-semibold text-slate-700">{data.assessment_id}</span> • {t.results.modelVersion}: {data.model_version}
          </p>
        </div>
        
        <div className="text-right">
          <div className="text-3xl font-extrabold text-slate-900 font-mono">
            {data.experimental_score.toFixed(4)}
          </div>
          <p className="text-[11px] text-slate-500 font-medium">{t.results.scoreLabel}</p>
        </div>
      </div>

      {/* Tri-Zone Affinity Visual Progress Meter */}
      <div className="space-y-3 pt-2">
        <div className="flex justify-between text-xs font-bold text-slate-700">
          <span className="flex items-center gap-1 text-emerald-700">
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
            {t.results.lowerAffinity} (0.0 – 0.39)
          </span>
          <span className="flex items-center gap-1 text-amber-700">
            <span className="w-2 h-2 rounded-full bg-amber-500"></span>
            {t.results.moderateAffinity} (0.40 – 0.64)
          </span>
          <span className="flex items-center gap-1 text-rose-700">
            <span className="w-2 h-2 rounded-full bg-rose-500"></span>
            {t.results.elevatedAffinity} (0.65 – 1.0)
          </span>
        </div>

        {/* Outer Visual Gauge Track */}
        <div className="relative pt-6 pb-2">
          {/* Floating Pointer / Needle Badge */}
          <div
            className="absolute top-0 -translate-x-1/2 transition-all duration-700 z-10"
            style={{ left: `${clampedPercent}%` }}
          >
            <div className="flex flex-col items-center">
              <span className="px-2 py-0.5 bg-slate-900 text-white text-[11px] font-mono font-bold rounded-md shadow-md whitespace-nowrap">
                {data.experimental_score.toFixed(4)} ({scorePercent}%)
              </span>
              <div className="w-0 h-0 border-l-[4px] border-l-transparent border-r-[4px] border-r-transparent border-t-[5px] border-t-slate-900"></div>
            </div>
          </div>

          {/* Meter Track Bar */}
          <div
            className="w-full h-6 rounded-full p-1 relative shadow-inner overflow-hidden border border-slate-300"
            style={{
              background: 'linear-gradient(90deg, rgba(16,185,129,0.18) 0%, rgba(16,185,129,0.18) 40%, rgba(245,158,11,0.22) 40%, rgba(245,158,11,0.22) 65%, rgba(225,29,72,0.25) 65%, rgba(225,29,72,0.25) 100%)'
            }}
          >
            {/* Zone Threshold Dividers */}
            <div className="absolute top-0 bottom-0 left-[40%] w-[1.5px] bg-slate-400/60 z-0"></div>
            <div className="absolute top-0 bottom-0 left-[65%] w-[1.5px] bg-slate-400/60 z-0"></div>

            {/* Filled Progress Bar */}
            <div
              className="h-full rounded-full transition-all duration-1000 shadow-sm relative z-0"
              style={{
                width: `${clampedPercent}%`,
                background: gradientBg,
                minWidth: '16px'
              }}
            />
          </div>

          {/* Scale Labels */}
          <div className="flex justify-between text-[10px] text-slate-500 font-mono mt-1 px-1">
            <span>0.0</span>
            <span className="text-amber-800 font-bold">0.40 (Caution)</span>
            <span className="text-rose-800 font-bold">0.65 (High Risk)</span>
            <span>1.0</span>
          </div>
        </div>
      </div>

      {/* Qualified Summary Box */}
      <div className="bg-teal-50/70 border border-teal-200 rounded-xl p-4 text-xs text-teal-900 space-y-1.5">
        <div className="flex items-center gap-2 font-bold text-teal-950">
          <ShieldCheck className="w-4 h-4 text-teal-700" />
          <span>{t.results.summaryTitle}</span>
        </div>
        <p className="leading-relaxed font-medium">
          {summaryText}
        </p>
      </div>

      {/* Calibration & Uncertainty Notices */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
        <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-200 space-y-1">
          <p className="font-bold text-slate-800 flex items-center gap-1.5">
            <Info className="w-3.5 h-3.5 text-slate-600" /> {t.results.calibTitle}
          </p>
          <p className="text-slate-600 text-[11px] leading-relaxed">
            {calibText}
          </p>
        </div>
        <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-200 space-y-1">
          <p className="font-bold text-slate-800 flex items-center gap-1.5">
            <AlertCircle className="w-3.5 h-3.5 text-slate-600" /> {t.results.uncertTitle}
          </p>
          <p className="text-slate-600 text-[11px] leading-relaxed">
            {uncertText}
          </p>
        </div>
      </div>

      {/* Disclaimers List */}
      <div className="bg-amber-50/60 border border-amber-200/80 rounded-xl p-4 space-y-2">
        <h4 className="text-xs font-bold text-amber-950 uppercase tracking-wider">{t.results.disclaimersTitle}</h4>
        <ul className="list-disc list-inside space-y-1 text-[11px] text-amber-900">
          {disclaimersList.map((disc, idx) => (
            <li key={idx} className="leading-relaxed">{disc}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};
