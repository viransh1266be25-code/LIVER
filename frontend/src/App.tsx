import React, { Suspense, lazy, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { LanguageProvider, useLanguage } from './i18n/LanguageContext';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { ChatbotWidget } from './components/ChatbotWidget';

// Lazy-loaded routes for code-splitting and faster initial bundle loading
const LandingPage = lazy(() => import('./pages/LandingPage').then(m => ({ default: m.LandingPage })));
const HowItWorksPage = lazy(() => import('./pages/HowItWorksPage').then(m => ({ default: m.HowItWorksPage })));
const AssessmentPage = lazy(() => import('./pages/AssessmentPage').then(m => ({ default: m.AssessmentPage })));
const ReportUploadPage = lazy(() => import('./pages/ReportUploadPage').then(m => ({ default: m.ReportUploadPage })));
const ResultsDashboardPage = lazy(() => import('./pages/ResultsDashboardPage').then(m => ({ default: m.ResultsDashboardPage })));
const EducationHubPage = lazy(() => import('./pages/EducationHubPage').then(m => ({ default: m.EducationHubPage })));
const ModelTransparencyPage = lazy(() => import('./pages/ModelTransparencyPage').then(m => ({ default: m.ModelTransparencyPage })));
const PrivacyConsentPage = lazy(() => import('./pages/PrivacyConsentPage').then(m => ({ default: m.PrivacyConsentPage })));
const AboutPage = lazy(() => import('./pages/AboutPage').then(m => ({ default: m.AboutPage })));
const NotFoundPage = lazy(() => import('./pages/NotFoundPage').then(m => ({ default: m.NotFoundPage })));

const AppContent: React.FC = () => {
  const { language } = useLanguage();

  // Dynamic HTML lang attribute sync (en / hi)
  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 font-sans selection:bg-teal-600 selection:text-white">
      <Navbar />
      <main className="flex-1">
        <Suspense fallback={
          <div className="min-h-[60vh] flex flex-col items-center justify-center space-y-3">
            <div className="w-10 h-10 border-4 border-teal-700 border-t-transparent rounded-full animate-spin" />
            <span className="text-xs text-slate-500 font-medium">Loading Page Content...</span>
          </div>
        }>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/how-it-works" element={<HowItWorksPage />} />
            <Route path="/assessment" element={<AssessmentPage />} />
            <Route path="/upload-report" element={<ReportUploadPage />} />
            <Route path="/results" element={<ResultsDashboardPage />} />
            <Route path="/education" element={<EducationHubPage />} />
            <Route path="/transparency" element={<ModelTransparencyPage />} />
            <Route path="/privacy" element={<PrivacyConsentPage />} />
            <Route path="/about" element={<AboutPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </Suspense>
      </main>
      <ChatbotWidget />
      <Footer />
    </div>
  );
};

export const App: React.FC = () => {
  return (
    <LanguageProvider>
      <Router>
        <AppContent />
      </Router>
    </LanguageProvider>
  );
};

export default App;
