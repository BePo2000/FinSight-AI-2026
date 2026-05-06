'use client';

import React, { useState } from 'react';
import { Sparkles, Loader2, Lightbulb, RefreshCw } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

interface AIInsightsProps {
  marketData: any;
  onAnalysisComplete?: () => void;
  isDarkMode?: boolean;
  language?: 'en' | 'ar';
}

const UI_TEXT = {
  en: {
    title: 'AI Pattern Detection',
    subtitle: 'Gemini AI powered market analysis',
    analyze: 'Analyze Market',
    reanalyze: 'Re-analyze',
    analyzing: 'Gemini AI is scanning market patterns...',
    emptyTitle: 'No Analysis Yet',
    emptyDesc: 'Click "Analyze Market" to get AI-powered insights and detect chart patterns.',
    error: 'Analysis failed',
  },
  ar: {
    title: 'كشف الأنماط بالذكاء الاصطناعي',
    subtitle: 'تحليل السوق بواسطة Gemini AI',
    analyze: 'تحليل السوق',
    reanalyze: 'إعادة التحليل',
    analyzing: 'Gemini AI يفحص أنماط السوق...',
    emptyTitle: 'لا يوجد تحليل بعد',
    emptyDesc: 'اضغط على "تحليل السوق" للحصول على رؤى مدعومة بالذكاء الاصطناعي وكشف أنماط الرسوم البيانية.',
    error: 'فشل التحليل',
  },
};

export const AIInsights: React.FC<AIInsightsProps> = ({
  marketData,
  onAnalysisComplete,
  isDarkMode,
  language = 'en',
}) => {
  const [loading, setLoading] = useState(false);
  const [insights, setInsights] = useState<string | null>(null);

  const t = UI_TEXT[language];

  const generateInsights = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/ai-insights', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ marketData, language }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || `API ${res.status}`);
      }

      setInsights(data.analysis || 'No insights generated.');
      onAnalysisComplete?.();
    } catch (error: any) {
      setInsights(`**${t.error}:** ${error?.message || 'Unknown error'}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className={`rounded-2xl shadow-sm border transition-colors ${
        isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'
      }`}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-6 border-b"
        style={{ borderColor: isDarkMode ? '#3A506B' : '#f1f5f9' }}
      >
        <div className="flex items-center gap-3">
          <div
            className="p-2 rounded-xl"
            style={{ background: 'linear-gradient(135deg, #D4AF3722, #D4AF3744)' }}
          >
            <Sparkles className="w-5 h-5 text-[#D4AF37]" />
          </div>
          <div>
            <h2 className={`text-base font-bold leading-tight ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>
              {t.title}
            </h2>
            <p className="text-[11px] text-slate-500 leading-tight">{t.subtitle}</p>
          </div>
        </div>

        <button
          onClick={generateInsights}
          disabled={loading}
          className={`flex items-center gap-2 px-4 py-2 rounded-xl font-semibold text-sm transition-all disabled:opacity-50 ${
            insights
              ? isDarkMode
                ? 'bg-[#2A3B5C] text-slate-300 hover:bg-[#3A4B6C]'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
              : 'bg-[#D4AF37] text-white hover:bg-[#C5A017] shadow-md shadow-[#D4AF37]/20'
          }`}
        >
          {loading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : insights ? (
            <RefreshCw className="w-4 h-4" />
          ) : (
            <Sparkles className="w-4 h-4" />
          )}
          {insights ? t.reanalyze : t.analyze}
        </button>
      </div>

      {/* Body */}
      <div className="p-6">
        {/* Empty state */}
        {!insights && !loading && (
          <div
            className={`text-center py-10 rounded-xl border-2 border-dashed ${
              isDarkMode ? 'border-[#3A506B]' : 'border-slate-100'
            }`}
          >
            <div
              className="w-14 h-14 rounded-2xl flex items-center justify-center mx-auto mb-4"
              style={{ background: 'linear-gradient(135deg, #D4AF3715, #D4AF3730)' }}
            >
              <Lightbulb className="w-7 h-7 text-[#D4AF37]" />
            </div>
            <p className={`font-semibold mb-1 ${isDarkMode ? 'text-slate-300' : 'text-slate-700'}`}>
              {t.emptyTitle}
            </p>
            <p className="text-sm text-slate-500 max-w-xs mx-auto">{t.emptyDesc}</p>
          </div>
        )}

        {/* Loading state */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-12 gap-4">
            <div className="relative">
              <div className="w-16 h-16 rounded-full border-4 border-[#D4AF37]/20 animate-pulse" />
              <Loader2 className="w-8 h-8 text-[#D4AF37] animate-spin absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
            </div>
            <p className={`text-sm font-medium animate-pulse ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
              {t.analyzing}
            </p>
          </div>
        )}

        {/* Results */}
        {insights && !loading && (
          <div
            className={`rounded-xl border p-5 ${
              isDarkMode ? 'bg-[#0B132B] border-[#3A506B]' : 'bg-slate-50 border-slate-100'
            }`}
          >
            <div className={`prose prose-sm max-w-none ${isDarkMode ? 'prose-invert' : 'prose-slate'}`}>
              <ReactMarkdown>{insights}</ReactMarkdown>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
