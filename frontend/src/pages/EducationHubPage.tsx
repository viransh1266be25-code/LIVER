import React, { useEffect, useState } from 'react';
import { BookOpen, ShieldAlert, Activity, CheckCircle, Info } from 'lucide-react';
import { apiService } from '../services/api';
import { useLanguage } from '../i18n/LanguageContext';

export const EducationHubPage: React.FC = () => {
  const { t, language } = useLanguage();
  const [topics, setTopics] = useState<any[]>([]);
  const [lftRanges, setLftRanges] = useState<any[]>([]);

  useEffect(() => {
    apiService.getEducationContent().then((data) => {
      setTopics(data.topics || []);
      setLftRanges(data.lft_reference_ranges || []);
    }).catch(console.error);
  }, []);

  return (
    <div className="max-w-6xl mx-auto px-4 py-12 space-y-12">
      {/* Header */}
      <div className="text-center space-y-3">
        <span className="text-xs font-bold uppercase tracking-wider text-teal-700 bg-teal-50 px-3 py-1 rounded-full border border-teal-200">
          {language === 'hi' ? "चिकित्सकीय रूप से समीक्षित मार्गदर्शन" : "Medically Reviewed Guidance"}
        </span>
        <h1 className="text-3xl font-extrabold text-slate-900">
          {language === 'hi' ? "लिवर स्वास्थ्य शिक्षा केंद्र" : "Liver Health Education Hub"}
        </h1>
        <p className="text-sm text-slate-600 max-w-2xl mx-auto">
          {language === 'hi'
            ? "लिवर रोग, प्रयोगशाला परीक्षणों (LFT) और आपातकालीन लक्षणों पर व्यापक, सुलभ चिकित्सा जानकारी।"
            : "Comprehensive, accessible medical information regarding liver diseases, laboratory function tests, and emergency warning signs."}
        </p>
      </div>

      {/* Topics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {topics.map((topic) => (
          <div key={topic.id} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-3 hover:shadow-md transition-shadow">
            <span className="text-[10px] font-bold uppercase tracking-wider text-teal-700 bg-teal-50 px-2.5 py-0.5 rounded border border-teal-200">
              {topic.category}
            </span>
            <h3 className="text-lg font-bold text-slate-900">{topic.title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{topic.summary}</p>
            <div className="pt-2 space-y-1.5">
              <h4 className="text-[11px] font-bold text-slate-800 uppercase tracking-wider">Key Information</h4>
              <ul className="list-disc list-inside text-xs text-slate-600 space-y-1">
                {topic.key_facts.map((fact: string, idx: number) => (
                  <li key={idx} className="leading-relaxed">{fact}</li>
                ))}
              </ul>
            </div>
            <div className="pt-2 text-[10px] text-slate-400">Reviewed: {topic.last_reviewed}</div>
          </div>
        ))}
      </div>

      {/* LFT Reference Ranges Table */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-md p-6 space-y-4">
        <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <Activity className="w-5 h-5 text-teal-700" />
          <span>Liver Function Test (LFT) Reference Ranges</span>
        </h2>
        <div className="overflow-x-auto border border-slate-200 rounded-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-100 text-slate-700 uppercase font-semibold border-b border-slate-200">
                <th className="py-3 px-4">Parameter</th>
                <th className="py-3 px-4">Reference Range</th>
                <th className="py-3 px-4">Clinical Significance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {lftRanges.map((range, idx) => (
                <tr key={idx} className="hover:bg-slate-50">
                  <td className="py-3 px-4 font-bold text-slate-900">{range.parameter}</td>
                  <td className="py-3 px-4 font-mono font-semibold text-teal-800">{range.range}</td>
                  <td className="py-3 px-4 text-slate-600">{range.significance}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
