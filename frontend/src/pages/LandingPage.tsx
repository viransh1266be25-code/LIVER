import React from 'react';
import { Link } from 'react-router-dom';
import { Activity, ShieldCheck, ArrowRight, Upload, BookOpen, Lock } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export const LandingPage: React.FC = () => {
  const { t } = useLanguage();

  return (
    <div className="space-y-16 pb-16">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-teal-900 via-slate-900 to-slate-900 text-white pt-16 pb-20 rounded-b-[2.5rem] shadow-xl">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="max-w-3xl space-y-6">
            <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-teal-800/80 text-teal-200 border border-teal-700/60 shadow-inner">
              <ShieldCheck className="w-4 h-4 text-teal-300" />
              {t.hero.disclaimerBadge}
            </span>

            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight text-white">
              {t.hero.title}
            </h1>

            <p className="text-base sm:text-lg text-slate-300 leading-relaxed">
              {t.hero.subtitle}
            </p>

            <div className="pt-4 flex flex-wrap gap-4">
              <Link
                to="/assessment"
                className="inline-flex items-center gap-2.5 px-6 py-3.5 bg-teal-600 hover:bg-teal-700 text-white font-bold rounded-xl shadow-lg hover:shadow-teal-500/20 transition-all text-sm"
              >
                <span>{t.hero.ctaStart}</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/upload-report"
                className="inline-flex items-center gap-2.5 px-6 py-3.5 bg-slate-800 hover:bg-slate-700 text-slate-100 font-semibold rounded-xl border border-slate-700 transition-all text-sm"
              >
                <Upload className="w-4 h-4 text-teal-400" />
                <span>{t.hero.ctaUpload}</span>
              </Link>
              <Link
                to="/education"
                className="inline-flex items-center gap-2.5 px-6 py-3.5 bg-slate-800/60 hover:bg-slate-800 text-slate-300 font-medium rounded-xl border border-slate-700/60 transition-all text-sm"
              >
                <BookOpen className="w-4 h-4 text-slate-400" />
                <span>{t.hero.ctaExplore}</span>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Feature Cards Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
            {t.features.sectionTitle}
          </h2>
          <p className="text-xs sm:text-sm text-slate-600">
            {t.features.sectionSubtitle}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm hover:shadow-md transition-shadow space-y-3">
            <div className="w-12 h-12 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold">
              <Activity className="w-6 h-6" />
            </div>
            <h3 className="font-bold text-slate-900 text-lg">{t.features.shapTitle}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              {t.features.shapDesc}
            </p>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm hover:shadow-md transition-shadow space-y-3">
            <div className="w-12 h-12 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold">
              <Upload className="w-6 h-6" />
            </div>
            <h3 className="font-bold text-slate-900 text-lg">{t.features.ocrTitle}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              {t.features.ocrDesc}
            </p>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm hover:shadow-md transition-shadow space-y-3">
            <div className="w-12 h-12 rounded-xl bg-teal-100 text-teal-800 flex items-center justify-center font-bold">
              <Lock className="w-6 h-6" />
            </div>
            <h3 className="font-bold text-slate-900 text-lg">{t.features.privacyTitle}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">
              {t.features.privacyDesc}
            </p>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="max-w-4xl mx-auto px-4 space-y-6">
        <h2 className="text-xl font-bold text-slate-900 text-center">{t.faq.sectionTitle}</h2>
        <div className="space-y-4 text-xs">
          <div className="bg-white p-4 rounded-xl border border-slate-200 space-y-1">
            <h4 className="font-bold text-slate-900">{t.faq.q1}</h4>
            <p className="text-slate-600 leading-relaxed">
              {t.faq.a1}
            </p>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 space-y-1">
            <h4 className="font-bold text-slate-900">{t.faq.q2}</h4>
            <p className="text-slate-600 leading-relaxed">
              {t.faq.a2}
            </p>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200 space-y-1">
            <h4 className="font-bold text-slate-900">{t.faq.q3}</h4>
            <p className="text-slate-600 leading-relaxed">
              {t.faq.a3}
            </p>
          </div>
        </div>
      </section>
    </div>
  );
};
