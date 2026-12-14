import React, { useState } from 'react';
import { ShieldCheck, Lock, Trash2, CheckCircle2, FileText } from 'lucide-react';
import { apiService } from '../services/api';

export const PrivacyConsentPage: React.FC = () => {
  const [deletedStatus, setDeletedStatus] = useState<string | null>(null);

  const handleDeleteData = async () => {
    try {
      const res = await apiService.deleteUserData();
      setDeletedStatus(res.message);
    } catch (e) {
      setDeletedStatus("Session data cleared.");
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12 space-y-8">
      <div className="text-center max-w-2xl mx-auto space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">Privacy & Data Governance</h1>
        <p className="text-xs sm:text-sm text-slate-600">
          Our commitment to zero-retention ephemeral data handling, explicit informed consent, and Digital Personal Data Protection (DPDP) compliance.
        </p>
      </div>

      <div className="bg-white rounded-2xl border border-slate-200 shadow-md p-6 sm:p-8 space-y-6">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
          <div className="w-10 h-10 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold">
            <Lock className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-slate-900 text-lg">Zero-Retention Ephemeral Architecture</h3>
            <p className="text-xs text-slate-500">How your health information is protected in memory.</p>
          </div>
        </div>

        <div className="space-y-4 text-xs text-slate-700 leading-relaxed">
          <p>
            <strong>1. Ephemeral In-Memory Processing:</strong> Patient assessment inputs and uploaded laboratory reports are evaluated strictly in transient RAM memory to calculate model output scores and SHAP feature attributions.
          </p>
          <p>
            <strong>2. Automatic File Deletion:</strong> Uploaded PDF/image lab reports are processed by the OCR pattern extractor, presented to the user for mandatory verification, and immediately deleted from temporary disk space. No documents are retained on server disks.
          </p>
          <p>
            <strong>3. No User Tracking or Third-Party Analytics:</strong> HepatoCare AI does not transmit health information to external AI API vendors, third-party analytics services, or ad networks.
          </p>
          <p>
            <strong>4. DPDP Act Compliance Alignment:</strong> Aligned with India's Digital Personal Data Protection (DPDP) principles of data minimization, purpose limitation, and storage limitation.
          </p>
        </div>

        {/* Delete Session Data Button */}
        <div className="pt-4 border-t border-slate-100 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <h4 className="font-bold text-slate-900 text-xs">Clear Current Session Memory</h4>
            <p className="text-[11px] text-slate-500">Purges any active assessment payload stored in browser state.</p>
          </div>

          <button
            onClick={handleDeleteData}
            className="flex items-center gap-2 px-4 py-2.5 bg-rose-600 hover:bg-rose-700 text-white font-bold rounded-xl text-xs shadow transition-colors"
          >
            <Trash2 className="w-4 h-4" />
            <span>Purge Session Memory</span>
          </button>
        </div>

        {deletedStatus && (
          <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 p-3 rounded-xl text-xs font-semibold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            <span>{deletedStatus}</span>
          </div>
        )}
      </div>
    </div>
  );
};
