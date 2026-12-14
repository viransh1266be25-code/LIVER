import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts';
import { Info, HelpCircle } from 'lucide-react';
import { FeatureAttribution } from '../types';
import { useLanguage } from '../i18n/LanguageContext';

interface ShapExplanationCardProps {
  explanations: FeatureAttribution[];
}

export const ShapExplanationCard: React.FC<ShapExplanationCardProps> = ({ explanations }) => {
  const { t, language } = useLanguage();

  const chartData = explanations.map((item) => ({
    name: item.display_name,
    shap: item.shap_value,
    impact: item.impact_direction,
    value: item.value,
    explanation: item.plain_language_explanation
  })).sort((a, b) => Math.abs(b.shap) - Math.abs(a.shap));

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-6">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-2">
        <div>
          <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <span>{t.results.shapTitle}</span>
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            {t.results.shapSubtitle}
          </p>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1 font-semibold text-rose-600">
            <span className="w-3 h-3 rounded bg-rose-500 inline-block"></span>
            {language === 'hi' ? 'जोखिम बढ़ाया' : 'Increased Score'}
          </span>
          <span className="flex items-center gap-1 font-semibold text-teal-600">
            <span className="w-3 h-3 rounded bg-teal-600 inline-block"></span>
            {language === 'hi' ? 'जोखिम घटाया' : 'Decreased Score'}
          </span>
        </div>
      </div>

      {/* Recharts Bar Visualization */}
      <div className="h-72 w-full pt-2">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={chartData}
            layout="vertical"
            margin={{ top: 5, right: 30, left: 120, bottom: 5 }}
          >
            <XAxis type="number" domain={['auto', 'auto']} tickFormatter={(v) => v.toFixed(2)} />
            <YAxis type="category" dataKey="name" tick={{ fontSize: 11, fill: '#334155', fontWeight: 500 }} />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const data = payload[0].payload;
                  return (
                    <div className="bg-slate-900 text-white p-3 rounded-lg shadow-xl text-xs max-w-xs space-y-1">
                      <p className="font-bold text-teal-300">{data.name}</p>
                      <p className="text-slate-200">Value: <span className="font-semibold text-white">{data.value}</span></p>
                      <p className="text-slate-200">SHAP Attribution: <span className="font-semibold text-white">{data.shap > 0 ? `+${data.shap}` : data.shap}</span></p>
                      <p className="text-slate-300 text-[11px] leading-relaxed pt-1 border-t border-slate-700">{data.explanation}</p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <ReferenceLine x={0} stroke="#94a3b8" strokeDasharray="3 3" />
            <Bar dataKey="shap" radius={[0, 4, 4, 0]}>
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.shap > 0 ? '#f43f5e' : '#0d9488'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Feature Explanations Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-4 border-t border-slate-100">
        {explanations.map((item) => (
          <div
            key={item.feature}
            className={`p-3.5 rounded-xl border text-xs space-y-1 ${
              item.shap_value > 0 ? 'bg-rose-50/50 border-rose-200/80' : 'bg-teal-50/50 border-teal-200/80'
            }`}
          >
            <div className="flex justify-between items-center font-bold">
              <span className="text-slate-900">{item.display_name}</span>
              <span className={item.shap_value > 0 ? 'text-rose-700' : 'text-teal-700'}>
                {item.value} {item.shap_value > 0 ? '(+ Impact)' : '(- Impact)'}
              </span>
            </div>
            <p className="text-slate-600 leading-relaxed text-[11px]">
              {item.plain_language_explanation}
            </p>
          </div>
        ))}
      </div>

      {/* Qualification Disclaimer */}
      <div className="bg-slate-50 p-3.5 rounded-xl border border-slate-200 text-[11px] text-slate-600 flex items-start gap-2">
        <Info className="w-4 h-4 text-teal-700 shrink-0 mt-0.5" />
        <p>
          <strong>Methodological Note:</strong> SHAP values describe statistical model feature influence on this specific prediction relative to dataset averages. They represent mathematical model behavior, <strong>not biological causation</strong> or medical proof.
        </p>
      </div>
    </div>
  );
};
