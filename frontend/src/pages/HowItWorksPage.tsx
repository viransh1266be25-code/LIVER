import React from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck, CheckCircle2, AlertTriangle, ArrowRight, UserCheck, FileText, Cpu, BookOpen } from 'lucide-react';

export const HowItWorksPage: React.FC = () => {
  return (
    <div className="max-w-5xl mx-auto px-4 py-12 space-y-12">
      {/* Header */}
      <div className="text-center space-y-3">
        <span className="text-xs font-bold uppercase tracking-wider text-teal-700 bg-teal-50 px-3 py-1 rounded-full border border-teal-200">
          Methodology & Clinical Safety
        </span>
        <h1 className="text-3xl font-extrabold text-slate-900">How HepatoCare AI Works</h1>
        <p className="text-sm text-slate-600 max-w-2xl mx-auto">
          A step-by-step overview of our 5-stage patient workflow and the critical distinction between AI screening support and clinical medical diagnosis.
        </p>
      </div>

      {/* 5-Step Workflow Cards */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2 text-center">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold mx-auto">1</div>
          <h3 className="font-bold text-slate-900 text-sm">Enter Info</h3>
          <p className="text-[11px] text-slate-500">Provide age, gender, and clinical LFT values.</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2 text-center">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold mx-auto">2</div>
          <h3 className="font-bold text-slate-900 text-sm">Upload Report</h3>
          <p className="text-[11px] text-slate-500">Optionally parse PDF or image lab reports via OCR.</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2 text-center">
          <div className="w-10 h-10 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center font-bold mx-auto">3</div>
          <h3 className="font-bold text-slate-900 text-sm">Verify Values</h3>
          <p className="text-[11px] text-slate-500">Confirm every extracted metric in the verification grid.</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2 text-center">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold mx-auto">4</div>
          <h3 className="font-bold text-slate-900 text-sm">Run AI Model</h3>
          <p className="text-[11px] text-slate-500">Evaluate screening affinity score on ILPD schema.</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2 text-center">
          <div className="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center font-bold mx-auto">5</div>
          <h3 className="font-bold text-slate-900 text-sm">Review & Guidance</h3>
          <p className="text-[11px] text-slate-500">Inspect SHAP attributions and physician follow-up advice.</p>
        </div>
      </div>

      {/* Comparison Table: Screening vs Diagnosis */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-md p-6 space-y-4">
        <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-teal-700" />
          <span>Screening Support vs. Clinical Medical Diagnosis</span>
        </h2>

        <div className="overflow-x-auto border border-slate-200 rounded-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-100 text-slate-700 uppercase font-semibold border-b border-slate-200">
                <th className="py-3 px-4">Feature</th>
                <th className="py-3 px-4 text-teal-800">HepatoCare AI Research Prototype</th>
                <th className="py-3 px-4 text-slate-800">Qualified Physician & Clinical Evaluation</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              <tr>
                <td className="py-3 px-4 font-bold text-slate-900">Primary Purpose</td>
                <td className="py-3 px-4 text-slate-600">Educational risk screening pattern identification</td>
                <td className="py-3 px-4 text-slate-900 font-semibold">Definitive medical diagnosis and treatment planning</td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-bold text-slate-900">Output Scope</td>
                <td className="py-3 px-4 text-slate-600">Qualified statistical score on 10 ILPD features</td>
                <td className="py-3 px-4 text-slate-900 font-semibold">Comprehensive clinical diagnosis (MASLD, Hepatitis, Cirrhosis)</td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-bold text-slate-900">Input Processing</td>
                <td className="py-3 px-4 text-slate-600">Human-verified LFT lab numbers only</td>
                <td className="py-3 px-4 text-slate-900 font-semibold">Physical examination, imaging, biopsy, and patient history</td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-bold text-slate-900">Regulatory Approval</td>
                <td className="py-3 px-4 text-amber-700 font-semibold">Research Prototype (No FDA/CE approval)</td>
                <td className="py-3 px-4 text-emerald-700 font-semibold">Licensed Medical Doctor / Board-Certified Hepatologist</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
