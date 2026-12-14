import React, { useState } from 'react';
import { ArrowRight, ArrowLeft, CheckCircle2, Info, AlertTriangle, ShieldCheck } from 'lucide-react';
import { MLClinicalFeatures, ContextualPatientHistory, AssessmentRequestPayload } from '../../types';

interface AssessmentWizardProps {
  onSubmit: (payload: AssessmentRequestPayload) => void;
}

export const AssessmentWizard: React.FC<AssessmentWizardProps> = ({ onSubmit }) => {
  const [currentStep, setCurrentStep] = useState<number>(1);
  const [consentGiven, setConsentGiven] = useState<boolean>(true);

  // 10 ML Clinical Features
  const [clinicalFeatures, setClinicalFeatures] = useState<MLClinicalFeatures>({
    Age: 45,
    Gender: 'Male',
    Total_Bilirubin: 1.2,
    Direct_Bilirubin: 0.4,
    Alkaline_Phosphotase: 210,
    Alamine_Aminotransferase: 45,
    Aspartate_Aminotransferase: 42,
    Total_Protiens: 6.8,
    Albumin: 3.4,
    Albumin_and_Globulin_Ratio: 1.0
  });

  // Isolated Contextual Patient History (NOT passed to ML model)
  const [symptoms, setSymptoms] = useState<string[]>([]);
  const [history, setHistory] = useState<string[]>([]);
  const [emergencyFlags, setEmergencyFlags] = useState<string[]>([]);

  const availableSymptoms = ["Fatigue", "Nausea", "Loss of Appetite", "Mild Right Upper Abdominal Pain", "Dark Urine"];
  const availableHistory = ["Non-Alcoholic Fatty Liver (MASLD)", "Type 2 Diabetes", "High Cholesterol", "Hypertension", "Family History of Liver Disease"];
  const emergencyOptions = ["Vomiting Blood", "Confusion / Disorientation", "Severe Abdominal Swelling", "Black Tarry Stool"];

  const toggleItem = (list: string[], setList: React.Dispatch<React.SetStateAction<string[]>>, item: string) => {
    if (list.includes(item)) {
      setList(list.filter((i) => i !== item));
    } else {
      setList([...list, item]);
    }
  };

  const handleNext = () => {
    if (currentStep < 4) setCurrentStep(currentStep + 1);
  };

  const handleBack = () => {
    if (currentStep > 1) setCurrentStep(currentStep - 1);
  };

  const handleSubmit = () => {
    const payload: AssessmentRequestPayload = {
      clinical_features: clinicalFeatures,
      contextual_history: {
        symptoms,
        medical_history: history,
        emergency_flags: emergencyFlags
      },
      consent_given: consentGiven
    };
    onSubmit(payload);
  };

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-lg overflow-hidden max-w-4xl mx-auto">
      {/* Wizard Progress Header */}
      <div className="bg-slate-900 text-white p-6">
        <div className="flex justify-between items-center mb-4">
          <div>
            <h2 className="text-xl font-bold">Liver Health Assessment Wizard</h2>
            <p className="text-xs text-slate-300 mt-0.5">Step {currentStep} of 4: {
              currentStep === 1 ? 'Demographics & Basic Info' :
              currentStep === 2 ? 'Contextual Symptoms & History' :
              currentStep === 3 ? 'Laboratory Function Test Values' :
              'Review & Informed Consent'
            }</p>
          </div>
          <span className="text-xs font-semibold px-3 py-1 bg-teal-800 text-teal-200 rounded-full">
            Research Screening Form
          </span>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden" role="progressbar" aria-valuenow={(currentStep / 4) * 100} aria-valuemin={0} aria-valuemax={100}>
          <div
            className="bg-teal-500 h-full transition-all duration-300"
            style={{ width: `${(currentStep / 4) * 100}%` }}
          />
        </div>
      </div>

      <div className="p-6 md:p-8 space-y-6">
        {/* STEP 1: Demographics */}
        {currentStep === 1 && (
          <div className="space-y-6">
            <h3 className="text-lg font-bold text-slate-900 border-b pb-2">Step 1: Patient Demographics</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label htmlFor="patient-age" className="block text-xs font-semibold text-slate-700 mb-1">
                  Age (years) <span className="text-rose-500" aria-hidden="true">*</span>
                </label>
                <input
                  id="patient-age"
                  name="patientAge"
                  type="number"
                  min={1}
                  max={120}
                  value={clinicalFeatures.Age}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Age: Number(e.target.value) })}
                  className="w-full px-4 py-2.5 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                  required
                  aria-required="true"
                />
                <p className="text-[11px] text-slate-500 mt-1">Age is a standard feature in the ILPD research dataset.</p>
              </div>

              <div>
                <label htmlFor="patient-gender" className="block text-xs font-semibold text-slate-700 mb-1">
                  Gender <span className="text-rose-500" aria-hidden="true">*</span>
                </label>
                <select
                  id="patient-gender"
                  name="patientGender"
                  value={clinicalFeatures.Gender}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Gender: e.target.value as any })}
                  className="w-full px-4 py-2.5 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                  required
                  aria-required="true"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                </select>
                <p className="text-[11px] text-slate-500 mt-1">Used to format model feature schema.</p>
              </div>
            </div>

            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 text-xs text-slate-600 flex items-start gap-2.5">
              <Info className="w-4 h-4 text-teal-700 shrink-0 mt-0.5" />
              <p>
                <strong>Privacy Notice:</strong> We request only the demographic parameters strictly necessary for running the 10-feature ILPD model schema. Your inputs are evaluated in ephemeral memory and are never stored in a permanent database.
              </p>
            </div>
          </div>
        )}

        {/* STEP 2: Symptoms & History */}
        {currentStep === 2 && (
          <div className="space-y-6">
            <div className="border-b pb-2 flex justify-between items-center">
              <h3 className="text-lg font-bold text-slate-900">Step 2: Symptoms & Contextual History</h3>
              <span className="text-xs bg-amber-100 text-amber-800 px-2.5 py-0.5 rounded font-semibold">
                Contextual Only • Isolated from ML Model
              </span>
            </div>

            <div className="bg-teal-50 border border-teal-200 rounded-xl p-3.5 text-xs text-teal-900 flex items-start gap-2.5">
              <ShieldCheck className="w-4 h-4 text-teal-700 shrink-0 mt-0.5" />
              <p>
                <strong>Safety Guardrail Notice:</strong> The symptoms and history options below are collected purely to provide tailored educational guidance and urgent triage alerts. <strong>They are NOT passed into the ML screening model</strong>, preserving model validity.
              </p>
            </div>

            {/* Emergency Red Flags */}
            <div className="space-y-2">
              <label className="block text-xs font-bold text-red-900 uppercase tracking-wider">
                Emergency Red-Flag Symptoms (Select if present)
              </label>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {emergencyOptions.map((item) => (
                  <button
                    key={item}
                    type="button"
                    onClick={() => toggleItem(emergencyFlags, setEmergencyFlags, item)}
                    aria-pressed={emergencyFlags.includes(item)}
                    className={`p-3 rounded-xl border text-xs font-semibold text-left transition-all ${
                      emergencyFlags.includes(item)
                        ? 'bg-red-100 border-red-500 text-red-900 ring-2 ring-red-400'
                        : 'bg-white border-red-200 text-red-800 hover:bg-red-50'
                    }`}
                  >
                    ⚠️ {item}
                  </button>
                ))}
              </div>
            </div>

            {/* General Symptoms */}
            <div className="space-y-2">
              <label className="block text-xs font-bold text-slate-700">Self-Reported General Symptoms</label>
              <div className="flex flex-wrap gap-2">
                {availableSymptoms.map((sym) => (
                  <button
                    key={sym}
                    type="button"
                    onClick={() => toggleItem(symptoms, setSymptoms, sym)}
                    aria-pressed={symptoms.includes(sym)}
                    className={`px-3 py-2 rounded-xl text-xs font-semibold transition-all border ${
                      symptoms.includes(sym)
                        ? 'bg-teal-700 text-white border-teal-700'
                        : 'bg-slate-100 text-slate-700 border-slate-200 hover:bg-slate-200'
                    }`}
                  >
                    {sym}
                  </button>
                ))}
              </div>
            </div>

            {/* Medical History */}
            <div className="space-y-2">
              <label className="block text-xs font-bold text-slate-700">Existing Health Conditions</label>
              <div className="flex flex-wrap gap-2">
                {availableHistory.map((cond) => (
                  <button
                    key={cond}
                    type="button"
                    onClick={() => toggleItem(history, setHistory, cond)}
                    aria-pressed={history.includes(cond)}
                    className={`px-3 py-2 rounded-xl text-xs font-semibold transition-all border ${
                      history.includes(cond)
                        ? 'bg-teal-700 text-white border-teal-700'
                        : 'bg-slate-100 text-slate-700 border-slate-200 hover:bg-slate-200'
                    }`}
                  >
                    {cond}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* STEP 3: LFT Values */}
        {currentStep === 3 && (
          <div className="space-y-6">
            <h3 className="text-lg font-bold text-slate-900 border-b pb-2">Step 3: Laboratory Function Test (LFT) Values</h3>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label htmlFor="total-bilirubin" className="block text-xs font-semibold text-slate-700 mb-1">Total Bilirubin (mg/dL)</label>
                <input
                  id="total-bilirubin"
                  name="totalBilirubin"
                  type="number"
                  step="0.1"
                  value={clinicalFeatures.Total_Bilirubin}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Total_Bilirubin: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 0.3 - 1.2 mg/dL</span>
              </div>

              <div>
                <label htmlFor="direct-bilirubin" className="block text-xs font-semibold text-slate-700 mb-1">Direct Bilirubin (mg/dL)</label>
                <input
                  id="direct-bilirubin"
                  name="directBilirubin"
                  type="number"
                  step="0.1"
                  value={clinicalFeatures.Direct_Bilirubin}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Direct_Bilirubin: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 0.0 - 0.3 mg/dL</span>
              </div>

              <div>
                <label htmlFor="alkaline-phosphatase" className="block text-xs font-semibold text-slate-700 mb-1">Alkaline Phosphatase (ALP) (U/L)</label>
                <input
                  id="alkaline-phosphatase"
                  name="alkalinePhosphatase"
                  type="number"
                  value={clinicalFeatures.Alkaline_Phosphotase}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Alkaline_Phosphotase: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 44 - 147 U/L</span>
              </div>

              <div>
                <label htmlFor="alt-sgpt" className="block text-xs font-semibold text-slate-700 mb-1">ALT / SGPT (U/L)</label>
                <input
                  id="alt-sgpt"
                  name="altSgpt"
                  type="number"
                  value={clinicalFeatures.Alamine_Aminotransferase}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Alamine_Aminotransferase: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 7 - 56 U/L</span>
              </div>

              <div>
                <label htmlFor="ast-sgot" className="block text-xs font-semibold text-slate-700 mb-1">AST / SGOT (U/L)</label>
                <input
                  id="ast-sgot"
                  name="astSgot"
                  type="number"
                  value={clinicalFeatures.Aspartate_Aminotransferase}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Aspartate_Aminotransferase: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 10 - 40 U/L</span>
              </div>

              <div>
                <label htmlFor="total-proteins" className="block text-xs font-semibold text-slate-700 mb-1">Total Proteins (g/dL)</label>
                <input
                  id="total-proteins"
                  name="totalProteins"
                  type="number"
                  step="0.1"
                  value={clinicalFeatures.Total_Protiens}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Total_Protiens: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 6.0 - 8.3 g/dL</span>
              </div>

              <div>
                <label htmlFor="albumin" className="block text-xs font-semibold text-slate-700 mb-1">Albumin (g/dL)</label>
                <input
                  id="albumin"
                  name="albumin"
                  type="number"
                  step="0.1"
                  value={clinicalFeatures.Albumin}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Albumin: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 3.5 - 5.0 g/dL</span>
              </div>

              <div>
                <label htmlFor="ag-ratio" className="block text-xs font-semibold text-slate-700 mb-1">Albumin / Globulin Ratio</label>
                <input
                  id="ag-ratio"
                  name="agRatio"
                  type="number"
                  step="0.01"
                  value={clinicalFeatures.Albumin_and_Globulin_Ratio}
                  onChange={(e) => setClinicalFeatures({ ...clinicalFeatures, Albumin_and_Globulin_Ratio: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-teal-500 focus:outline-none"
                />
                <span className="text-[10px] text-slate-400">Normal ref: 1.0 - 2.0</span>
              </div>
            </div>
          </div>
        )}

        {/* STEP 4: Review & Consent */}
        {currentStep === 4 && (
          <div className="space-y-6">
            <h3 className="text-lg font-bold text-slate-900 border-b pb-2">Step 4: Summary Review & Informed Consent</h3>

            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 text-xs space-y-3">
              <h4 className="font-bold text-slate-800">10 Verified ML Clinical Input Summary</h4>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2 font-mono text-[11px] text-slate-700">
                <div>Age: <span className="font-bold">{clinicalFeatures.Age}</span></div>
                <div>Gender: <span className="font-bold">{clinicalFeatures.Gender}</span></div>
                <div>Total Bilirubin: <span className="font-bold">{clinicalFeatures.Total_Bilirubin}</span></div>
                <div>Direct Bilirubin: <span className="font-bold">{clinicalFeatures.Direct_Bilirubin}</span></div>
                <div>ALP: <span className="font-bold">{clinicalFeatures.Alkaline_Phosphotase}</span></div>
                <div>ALT/SGPT: <span className="font-bold">{clinicalFeatures.Alamine_Aminotransferase}</span></div>
                <div>AST/SGOT: <span className="font-bold">{clinicalFeatures.Aspartate_Aminotransferase}</span></div>
                <div>Total Proteins: <span className="font-bold">{clinicalFeatures.Total_Protiens}</span></div>
                <div>Albumin: <span className="font-bold">{clinicalFeatures.Albumin}</span></div>
                <div>A/G Ratio: <span className="font-bold">{clinicalFeatures.Albumin_and_Globulin_Ratio}</span></div>
              </div>
            </div>

            {/* Informed Consent Toggle */}
            <div className="bg-teal-50/80 border border-teal-200 rounded-xl p-4 space-y-3">
              <label htmlFor="informed-consent-checkbox" className="flex items-start gap-3 cursor-pointer">
                <input
                  id="informed-consent-checkbox"
                  type="checkbox"
                  checked={consentGiven}
                  onChange={(e) => setConsentGiven(e.target.checked)}
                  className="mt-1 w-4 h-4 text-teal-700 rounded border-slate-300 focus:ring-teal-500"
                />
                <div className="text-xs text-teal-950 space-y-1">
                  <span className="font-bold block">Explicit Informed Research Consent</span>
                  <p className="text-[11px] text-teal-900 leading-relaxed">
                    I understand that HepatoCare AI is strictly an educational research prototype. I acknowledge that predictions do NOT constitute medical diagnoses, and I agree to use this application for educational screening purposes only.
                  </p>
                </div>
              </label>
            </div>
          </div>
        )}

        {/* Wizard Controls */}
        <div className="pt-6 border-t border-slate-200 flex justify-between items-center">
          {currentStep > 1 ? (
            <button
              type="button"
              onClick={handleBack}
              className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold rounded-xl transition-colors"
            >
              <ArrowLeft className="w-4 h-4" />
              <span>Back</span>
            </button>
          ) : (
            <div />
          )}

          {currentStep < 4 ? (
            <button
              type="button"
              onClick={handleNext}
              className="flex items-center gap-2 px-6 py-2.5 bg-teal-700 hover:bg-teal-800 text-white text-xs font-bold rounded-xl shadow-md transition-colors"
            >
              <span>Next Step</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              type="button"
              disabled={!consentGiven}
              onClick={handleSubmit}
              className={`flex items-center gap-2 px-8 py-3 text-white text-sm font-bold rounded-xl shadow-lg transition-all ${
                consentGiven
                  ? 'bg-emerald-600 hover:bg-emerald-700 shadow-emerald-600/20'
                  : 'bg-slate-400 cursor-not-allowed'
              }`}
            >
              <span>Run AI Research Screening</span>
              <CheckCircle2 className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
