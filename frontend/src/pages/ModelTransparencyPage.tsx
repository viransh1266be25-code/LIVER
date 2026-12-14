import React, { useEffect, useState } from 'react';
import { ModelTransparencyCard } from '../components/ModelTransparencyCard';
import { ModelCardInfo } from '../types';
import { apiService } from '../services/api';

export const ModelTransparencyPage: React.FC = () => {
  const [modelCard, setModelCard] = useState<ModelCardInfo | undefined>(undefined);

  useEffect(() => {
    apiService.getModelInfo().then(setModelCard).catch(console.error);
  }, []);

  return (
    <div className="max-w-6xl mx-auto px-4 py-12 space-y-8">
      <div className="text-center max-w-2xl mx-auto space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900">Model Transparency & Research Card</h1>
        <p className="text-xs sm:text-sm text-slate-600">
          Open-science documentation of dataset provenance, model training benchmarks, demographic fairness audits, and population limitations.
        </p>
      </div>

      <ModelTransparencyCard cardInfo={modelCard} />
    </div>
  );
};
