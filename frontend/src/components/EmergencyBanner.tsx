import React from 'react';
import { AlertTriangle, PhoneCall, Hospital } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

interface EmergencyBannerProps {
  message?: string;
}

export const EmergencyBanner: React.FC<EmergencyBannerProps> = ({ message }) => {
  const { t } = useLanguage();

  return (
    <div className="bg-red-50 border-2 border-red-500/80 rounded-2xl p-5 shadow-lg my-6 animate-pulse-subtle">
      <div className="flex items-start gap-4">
        <div className="w-12 h-12 rounded-xl bg-red-600 text-white flex items-center justify-center shrink-0 shadow-md">
          <AlertTriangle className="w-7 h-7" />
        </div>
        <div className="space-y-2 flex-1">
          <h3 className="text-red-900 font-bold text-lg flex items-center gap-2">
            <span>{t.emergency.alertTitle}</span>
            <span className="text-xs bg-red-200 text-red-800 px-2 py-0.5 rounded-full font-semibold uppercase">
              Immediate Care Required
            </span>
          </h3>
          <p className="text-red-800 text-sm leading-relaxed font-medium">
            {message || t.emergency.alertMessage}
          </p>
          <div className="pt-2 flex flex-wrap gap-3">
            <a
              href="tel:112"
              className="inline-flex items-center gap-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-xs font-bold rounded-lg transition-colors shadow"
            >
              <PhoneCall className="w-4 h-4" />
              <span>Call Emergency Services (112)</span>
            </a>
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-red-100 text-red-900 text-xs font-semibold rounded-lg">
              <Hospital className="w-4 h-4 text-red-700" />
              <span>Visit Nearest Emergency Department</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
