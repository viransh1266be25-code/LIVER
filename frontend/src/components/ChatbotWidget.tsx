import React, { useState, useRef, useEffect } from 'react';
import { MessageSquare, X, Send, Bot, Sparkles, AlertCircle, FileText, ChevronRight, Settings as SettingsIcon, Key, Check } from 'lucide-react';
import { apiService } from '../services/api';
import { useLanguage } from '../i18n/LanguageContext';

interface Message {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  timestamp: string;
  topics?: string[];
}

export const ChatbotWidget: React.FC = () => {
  const { t, language } = useLanguage();
  const [isOpen, setIsOpen] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [reportContext, setReportContext] = useState<any>(null);
  
  // Real LLM Provider Settings
  const [showSettings, setShowSettings] = useState(false);
  const [llmProvider, setLlmProvider] = useState<'builtin' | 'gemini' | 'groq' | 'openai'>(() => {
    return (localStorage.getItem('hepatocare_llm_provider') as any) || 'builtin';
  });
  const [apiKey, setApiKey] = useState(() => {
    return localStorage.getItem('hepatocare_llm_key') || '';
  });

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Load and listen for active report context
  useEffect(() => {
    const loadReport = () => {
      try {
        const stored = sessionStorage.getItem('hepatocare_active_report');
        if (stored) {
          const parsed = JSON.parse(stored);
          setReportContext(parsed);
        }
      } catch (e) {
        console.error(e);
      }
    };

    loadReport();
    window.addEventListener('hepatocare_report_updated', loadReport);

    const handleOpenChat = (e: any) => {
      setIsOpen(true);
      if (e.detail?.query) {
        setTimeout(() => {
          handleSendMessage(e.detail.query);
        }, 150);
      }
    };

    window.addEventListener('hepatocare_open_chat', handleOpenChat as EventListener);

    return () => {
      window.removeEventListener('hepatocare_report_updated', loadReport);
      window.removeEventListener('hepatocare_open_chat', handleOpenChat as EventListener);
    };
  }, []);

  const getInitialTopics = () => {
    if (reportContext) {
      return language === 'hi'
        ? ['मेरी रिपोर्ट का सरल अर्थ समझाइए', 'ALT/SGPT को कैसे कम करें?', 'मेरी रिपोर्ट के अनुसार क्या खाएं?', 'क्या स्थिति गंभीर है?']
        : ['Explain my report in plain language', 'How to reduce elevated ALT/AST?', 'What diet fits my lab numbers?', 'Should I see a specialist?'];
    }
    return [t.chatbot.q1, t.chatbot.q2, t.chatbot.q3, t.chatbot.q4];
  };

  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      sender: 'assistant',
      text: t.chatbot.greeting,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      topics: [t.chatbot.q1, t.chatbot.q2, t.chatbot.q3, t.chatbot.q4]
    }
  ]);

  // Auto-scroll to bottom of messages
  useEffect(() => {
    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isOpen]);

  // Update welcome greeting when language changes if only welcome is present
  useEffect(() => {
    setMessages((prev) => {
      if (prev.length === 1 && prev[0].id === 'welcome') {
        return [
          {
            id: 'welcome',
            sender: 'assistant',
            text: t.chatbot.greeting,
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            topics: getInitialTopics()
          }
        ];
      }
      return prev;
    });
  }, [language, t, reportContext]);

  const handleSendMessage = async (textToSend?: string) => {
    const query = (textToSend || inputValue).trim();
    if (!query || loading) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!textToSend) setInputValue('');
    setLoading(true);

    try {
      const history = messages
        .filter((m) => m.id !== 'welcome')
        .slice(-6)
        .map((m) => ({ sender: m.sender, text: m.text }));
      const res = await apiService.sendChatMessage(
        query,
        language,
        reportContext,
        history,
        apiKey.trim(),
        llmProvider
      );
      const botMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: res.reply,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        topics: res.suggested_topics
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.error('Chat error:', err);
      // Fallback response in case backend connection is delayed
      const fallbackReply =
        language === 'hi'
          ? "हेपाटोकेयर एआई: आपका प्रश्न प्राप्त हुआ। लिवर स्वास्थ्य के लिए नियमित आहार, पानी, 30 मिनट व्यायाम और शून्य शराब महत्वपूर्ण है। विस्तृत सलाह के लिए अपने चिकित्सक से परामर्श लें।"
          : "HepatoCare AI: Liver enzymes (ALT, AST) reflect cellular health, while Bilirubin indicates bile excretion. Please consult your physician for individualized medical care.";

      const botMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: fallbackReply,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        topics: [t.chatbot.q1, t.chatbot.q2]
      };
      setMessages((prev) => [...prev, botMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed bottom-6 right-6 z-50 print:hidden font-sans">
      {/* Floating Toggle Button */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="flex items-center gap-2.5 px-4 py-3 bg-gradient-to-r from-teal-700 to-teal-800 hover:from-teal-800 hover:to-teal-900 text-white font-bold rounded-2xl shadow-xl hover:shadow-2xl transition-all transform hover:-translate-y-0.5 border border-teal-600/40"
          aria-label="Open HepatoCare Health Chatbot"
        >
          <div className="relative">
            <Bot className="w-5 h-5 text-teal-200" />
            <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-emerald-400 rounded-full border-2 border-teal-800 animate-pulse"></span>
          </div>
          <span className="text-xs tracking-wide">{t.chatbot.openBtn}</span>
        </button>
      )}

      {/* Chat Window */}
      {isOpen && (
        <div className="w-[360px] sm:w-[420px] h-[580px] max-h-[85vh] bg-white rounded-3xl shadow-2xl border border-slate-200 flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
          {/* Header */}
          <div className="bg-gradient-to-r from-teal-900 via-slate-900 to-slate-900 text-white p-4 flex items-center justify-between border-b border-teal-800/40">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-teal-700 text-teal-100 flex items-center justify-center font-bold shadow-md">
                <Bot className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-sm leading-tight">{t.chatbot.widgetTitle}</h3>
                <div className="flex items-center gap-1.5 text-[11px] text-teal-300">
                  <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                  <span>{t.chatbot.widgetStatus}</span>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-1.5">
              <button
                onClick={() => setShowSettings(!showSettings)}
                className={`p-1.5 rounded-lg transition-colors ${
                  showSettings ? 'bg-teal-700 text-white' : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`}
                title="AI Engine / LLM Model Settings"
                aria-label="AI Engine Settings"
              >
                <SettingsIcon className="w-4 h-4" />
              </button>

              <button
                onClick={() => setIsOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                aria-label="Close Chat"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          </div>

          {/* Real LLM Settings Drawer */}
          {showSettings && (
            <div className="bg-slate-900 border-b border-teal-800/60 p-4 text-xs text-slate-200 space-y-3 animate-in fade-in slide-in-from-top-2 duration-150">
              <div className="flex items-center justify-between">
                <span className="font-bold text-teal-300 flex items-center gap-1.5">
                  <Sparkles className="w-4 h-4 text-amber-400" />
                  <span>AI Engine / LLM Provider</span>
                </span>
                <span className="text-[10px] text-slate-400">Real GPT Mode</span>
              </div>

              <div className="grid grid-cols-2 gap-2 text-[11px]">
                <button
                  type="button"
                  onClick={() => setLlmProvider('builtin')}
                  className={`p-2 rounded-xl text-left border transition-all ${
                    llmProvider === 'builtin'
                      ? 'bg-teal-900/60 border-teal-400 text-white font-bold shadow-inner'
                      : 'bg-slate-800/60 border-slate-700 text-slate-300 hover:border-slate-600'
                  }`}
                >
                  <p className="font-medium">🤖 Built-in AI</p>
                  <p className="text-[9px] text-slate-400">Offline & Fast</p>
                </button>

                <button
                  type="button"
                  onClick={() => setLlmProvider('gemini')}
                  className={`p-2 rounded-xl text-left border transition-all ${
                    llmProvider === 'gemini'
                      ? 'bg-teal-900/60 border-teal-400 text-white font-bold shadow-inner'
                      : 'bg-slate-800/60 border-slate-700 text-slate-300 hover:border-slate-600'
                  }`}
                >
                  <p className="font-medium">✨ Google Gemini</p>
                  <p className="text-[9px] text-teal-300">1.5 Flash (Free)</p>
                </button>

                <button
                  type="button"
                  onClick={() => setLlmProvider('groq')}
                  className={`p-2 rounded-xl text-left border transition-all ${
                    llmProvider === 'groq'
                      ? 'bg-teal-900/60 border-teal-400 text-white font-bold shadow-inner'
                      : 'bg-slate-800/60 border-slate-700 text-slate-300 hover:border-slate-600'
                  }`}
                >
                  <p className="font-medium">🚀 Groq LLM</p>
                  <p className="text-[9px] text-amber-300">Llama-3.3 (Fast)</p>
                </button>

                <button
                  type="button"
                  onClick={() => setLlmProvider('openai')}
                  className={`p-2 rounded-xl text-left border transition-all ${
                    llmProvider === 'openai'
                      ? 'bg-teal-900/60 border-teal-400 text-white font-bold shadow-inner'
                      : 'bg-slate-800/60 border-slate-700 text-slate-300 hover:border-slate-600'
                  }`}
                >
                  <p className="font-medium">🧠 OpenAI</p>
                  <p className="text-[9px] text-emerald-300">GPT-4o-mini</p>
                </button>
              </div>

              {llmProvider !== 'builtin' && (
                <div className="space-y-1.5 pt-1">
                  <label className="text-[10px] text-slate-300 font-semibold flex items-center gap-1">
                    <Key className="w-3 h-3 text-teal-400" />
                    <span>Enter your {llmProvider.toUpperCase()} API Key:</span>
                  </label>
                  <input
                    type="password"
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder={
                      llmProvider === 'gemini'
                        ? 'AIzaSy...'
                        : llmProvider === 'groq'
                        ? 'gsk_...'
                        : 'sk-...'
                    }
                    className="w-full bg-slate-800 border border-slate-700 rounded-xl px-2.5 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-hidden focus:border-teal-400"
                  />
                  <p className="text-[9px] text-slate-400">
                    Your API key stays safe in your local browser storage and is never stored on our database.
                  </p>
                </div>
              )}

              <div className="flex justify-end pt-1">
                <button
                  type="button"
                  onClick={() => {
                    localStorage.setItem('hepatocare_llm_provider', llmProvider);
                    localStorage.setItem('hepatocare_llm_key', apiKey.trim());
                    setShowSettings(false);
                  }}
                  className="px-3.5 py-1.5 bg-teal-600 hover:bg-teal-500 text-white font-bold rounded-lg text-xs shadow-md transition-all flex items-center gap-1"
                >
                  <Check className="w-3.5 h-3.5" />
                  <span>Save & Apply</span>
                </button>
              </div>
            </div>
          )}

          {/* Active Report Indicator if loaded */}
          {reportContext && (
            <div className="bg-teal-50 border-b border-teal-200/80 px-4 py-2 flex items-center justify-between text-xs text-teal-900">
              <div className="flex items-center gap-1.5 font-medium truncate max-w-[260px]">
                <FileText className="w-3.5 h-3.5 text-teal-700 shrink-0" />
                <span className="truncate">
                  {language === 'hi'
                    ? `सक्रिय रिपोर्ट: ${reportContext.assessment_id}`
                    : `Active Report: ${reportContext.assessment_id}`}
                </span>
              </div>
              <span className={`text-[10px] px-2 py-0.5 rounded font-bold uppercase shrink-0 ${
                reportContext.score >= 0.65
                  ? 'bg-rose-100 text-rose-800'
                  : reportContext.score >= 0.40
                  ? 'bg-amber-100 text-amber-800'
                  : 'bg-emerald-100 text-emerald-800'
              }`}>
                {reportContext.score.toFixed(3)}
              </span>
            </div>
          )}

          {/* Messages Body */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3.5 bg-slate-50/60">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div className="flex items-end gap-1.5 max-w-[88%]">
                  {msg.sender === 'assistant' && (
                    <div className="w-6 h-6 rounded-full bg-teal-100 text-teal-700 flex items-center justify-center shrink-0 mb-1 text-xs">
                      <Bot className="w-3.5 h-3.5" />
                    </div>
                  )}

                  <div
                    className={`p-3.5 rounded-2xl text-xs leading-relaxed shadow-sm whitespace-pre-line ${
                      msg.sender === 'user'
                        ? 'bg-teal-700 text-white rounded-br-none'
                        : 'bg-white text-slate-800 border border-slate-200 rounded-bl-none'
                    }`}
                  >
                    {msg.text}
                  </div>
                </div>

                <span className="text-[10px] text-slate-400 mt-1 px-1">
                  {msg.timestamp}
                </span>

                {/* Suggested starter prompt chips ONLY on initial welcome before user sends anything */}
                {msg.id === 'welcome' && messages.length === 1 && msg.topics && msg.topics.length > 0 && (
                  <div className="mt-2 space-y-1.5 w-full pl-7">
                    <p className="text-[10px] font-semibold text-slate-500">{t.chatbot.quickTitle}</p>
                    <div className="flex flex-wrap gap-1.5">
                      {msg.topics.map((topic, i) => (
                        <button
                          key={i}
                          onClick={() => handleSendMessage(topic)}
                          className="text-[11px] text-teal-800 bg-teal-50 hover:bg-teal-100 border border-teal-200 rounded-lg px-2.5 py-1 text-left transition-colors font-medium shadow-2xs"
                        >
                          {topic}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-2 pl-7 text-xs text-slate-500">
                <div className="w-2 h-2 rounded-full bg-teal-600 animate-ping"></div>
                <span className="text-[11px] font-medium">HepatoCare AI is thinking...</span>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input & Send Bar */}
          <div className="p-3 bg-white border-t border-slate-200 space-y-2">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSendMessage();
              }}
              className="flex items-center gap-2"
            >
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder={t.chatbot.inputPlaceholder}
                className="flex-1 px-3.5 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-teal-500 focus:bg-white focus:outline-none transition-all"
              />
              <button
                type="submit"
                disabled={!inputValue.trim() || loading}
                className={`p-2.5 rounded-xl text-white transition-all shadow-md ${
                  inputValue.trim() && !loading
                    ? 'bg-teal-700 hover:bg-teal-800'
                    : 'bg-slate-300 cursor-not-allowed'
                }`}
                aria-label={t.chatbot.sendBtn}
              >
                <Send className="w-4 h-4" />
              </button>
            </form>

            <div className="flex items-center justify-center gap-1 text-[10px] text-slate-400 text-center">
              <AlertCircle className="w-3 h-3 text-slate-400 shrink-0" />
              <span>{t.chatbot.disclaimer}</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
