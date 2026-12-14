import React from 'react';
import { Link } from 'react-router-dom';
import { Activity, ShieldAlert, Lock, ExternalLink } from 'lucide-react';
import { useLanguage } from '../i18n/LanguageContext';

export const Footer: React.FC = () => {
  const { t } = useLanguage();

  return (
    <footer className="bg-slate-900 text-slate-300 pt-12 pb-8 border-t border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand Info */}
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-teal-600 text-white flex items-center justify-center font-bold">
                <Activity className="w-5 h-5 text-teal-200" />
              </div>
              <span className="font-bold text-white text-lg">{t.nav.brand}</span>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              {t.footer.brandDesc}
            </p>
            <div className="flex items-center gap-2 text-xs text-teal-400">
              <Lock className="w-3.5 h-3.5" />
              <span>{t.footer.zeroRetention}</span>
            </div>
          </div>

          {/* Platform Links */}
          <div>
            <h4 className="text-white text-sm font-semibold mb-3">{t.footer.navTitle}</h4>
            <ul className="space-y-2 text-xs">
              <li><Link to="/assessment" className="hover:text-teal-400 transition-colors">{t.nav.assessment}</Link></li>
              <li><Link to="/upload-report" className="hover:text-teal-400 transition-colors">{t.nav.uploadReport}</Link></li>
              <li><Link to="/education" className="hover:text-teal-400 transition-colors">{t.nav.education}</Link></li>
              <li><Link to="/transparency" className="hover:text-teal-400 transition-colors">{t.nav.transparency}</Link></li>
              <li><Link to="/how-it-works" className="hover:text-teal-400 transition-colors">{t.nav.howItWorks}</Link></li>
            </ul>
          </div>

          {/* Research & Compliance */}
          <div>
            <h4 className="text-white text-sm font-semibold mb-3">{t.footer.researchTitle}</h4>
            <ul className="space-y-2 text-xs">
              <li><Link to="/privacy" className="hover:text-teal-400 transition-colors">{t.nav.privacy}</Link></li>
              <li><Link to="/about" className="hover:text-teal-400 transition-colors">{t.nav.about}</Link></li>
              <li>
                <a
                  href="https://archive.ics.uci.edu/dataset/225/ilpd+indian+liver+patient+dataset"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-teal-400 transition-colors inline-flex items-center gap-1"
                >
                  UCI ILPD Dataset <ExternalLink className="w-3 h-3" />
                </a>
              </li>
              <li><span className="text-slate-500">Model Version: v1.0.0-research</span></li>
            </ul>
          </div>

          {/* Medical Notice Box */}
          <div className="bg-slate-800/80 rounded-xl p-4 border border-slate-700/60 text-xs space-y-2">
            <div className="flex items-center gap-1.5 text-amber-400 font-semibold">
              <ShieldAlert className="w-4 h-4 shrink-0" />
              <span>{t.footer.safetyTitle}</span>
            </div>
            <p className="text-slate-400 leading-relaxed text-[11px]">
              {t.footer.safetyDesc}
            </p>
          </div>
        </div>

        <div className="border-t border-slate-800 pt-6 flex flex-col md:flex-row justify-between items-center text-xs text-slate-500 gap-4">
          <p>© {new Date().getFullYear()} {t.footer.copyright}</p>
          <div className="flex items-center gap-4">
            <Link to="/privacy" className="hover:text-slate-400">{t.footer.privacyLink}</Link>
            <Link to="/transparency" className="hover:text-slate-400">{t.footer.modelCardLink}</Link>
            <Link to="/about" className="hover:text-slate-400">{t.footer.researchTeamLink}</Link>
          </div>
        </div>
      </div>
    </footer>
  );
};
