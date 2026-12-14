import React from 'react';
import { Activity, ShieldCheck, Users, Code, Cpu, Award } from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div className="max-w-5xl mx-auto px-4 py-12 space-y-12">
      <div className="text-center space-y-3">
        <span className="text-xs font-bold uppercase tracking-wider text-teal-700 bg-teal-50 px-3 py-1 rounded-full border border-teal-200">
          Multidisciplinary Engineering Excellence
        </span>
        <h1 className="text-3xl font-extrabold text-slate-900">About HepatoCare AI</h1>
        <p className="text-sm text-slate-600 max-w-2xl mx-auto">
          An explainable AI research platform developed through the collaboration of software architects, medical AI researchers, UI/UX accessibility specialists, and privacy engineers.
        </p>
      </div>

      {/* Team Roles Breakdown */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-2">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold mb-2">
            <Cpu className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-sm">Machine Learning & Medical AI</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Rigorous stratified cross-validation, Brier score probability calibration, SHAP feature attributions, and demographic fairness audits.
          </p>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-2">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold mb-2">
            <Code className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-sm">Full-Stack Architecture</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            FastAPI Python backend paired with a modern React + TypeScript frontend, designed with strict schema validation and typed API contracts.
          </p>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-2">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold mb-2">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-sm">Privacy & Clinical Safety</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Zero-retention ephemeral data handling, human-in-the-loop OCR verification, and explicit red-flag emergency triage warnings.
          </p>
        </div>
      </div>
    </div>
  );
};
