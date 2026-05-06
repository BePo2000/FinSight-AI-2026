'use client';

import React, { useState, useMemo } from 'react';
import { ArrowRightLeft, DollarSign } from 'lucide-react';

interface CurrencyConverterProps {
  currencies: any[];
  egpRate: number;
  isDarkMode?: boolean;
  language?: 'en' | 'ar';
}

export const CurrencyConverter: React.FC<CurrencyConverterProps> = ({
  currencies,
  egpRate,
  isDarkMode = false,
  language = 'en',
}) => {
  const [amount, setAmount] = useState<string>('1');
  const [fromCurr, setFromCurr] = useState<string>('USD');
  const [toCurr, setToCurr] = useState<string>('EGP');

  const allCurrencies = useMemo(() => {
    return [
      { code: 'EGP', name: language === 'ar' ? 'الجنيه المصري' : 'Egyptian Pound', rate: 1 },
      { code: 'USD', name: language === 'ar' ? 'الدولار الأمريكي' : 'US Dollar', rate: egpRate },
      ...currencies.map(c => ({ code: c.code, name: c.name, rate: c.rate }))
    ].sort((a, b) => a.code.localeCompare(b.code));
  }, [currencies, egpRate, language]);

  const handleSwap = () => {
    setFromCurr(toCurr);
    setToCurr(fromCurr);
  };

  const convertedAmount = useMemo(() => {
    const numAmount = parseFloat(amount) || 0;
    const fromRate = allCurrencies.find(c => c.code === fromCurr)?.rate || 1;
    const toRate = allCurrencies.find(c => c.code === toCurr)?.rate || 1;
    
    // Convert to EGP first, then to target currency
    // Since rates are 1 [Currency] = [Rate] EGP
    const inEgp = numAmount * fromRate;
    const result = inEgp / toRate;
    
    return result.toLocaleString(undefined, { maximumFractionDigits: 2, minimumFractionDigits: 2 });
  }, [amount, fromCurr, toCurr, allCurrencies]);

  const t = {
    title: language === 'ar' ? 'محول العملات' : 'Currency Converter',
    amount: language === 'ar' ? 'المبلغ' : 'Amount',
    from: language === 'ar' ? 'من' : 'From',
    to: language === 'ar' ? 'إلى' : 'To',
  };

  return (
    <div className={`p-6 rounded-2xl border shadow-sm ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
      <div className="flex items-center gap-3 mb-6">
        <div className={`p-2 rounded-lg ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-50'}`}>
          <DollarSign className={`w-5 h-5 ${isDarkMode ? 'text-[#D4AF37]' : 'text-slate-600'}`} />
        </div>
        <h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.title}</h2>
      </div>

      <div className="space-y-4">
        <div>
          <label className={`block text-xs font-semibold mb-2 uppercase tracking-wider ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
            {t.amount}
          </label>
          <input
            type="number"
            min="0"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            className={`w-full text-lg font-bold p-4 rounded-xl outline-none transition-all border ${
              isDarkMode 
                ? 'bg-[#0B132B] border-[#3A506B] text-white focus:border-[#D4AF37]' 
                : 'bg-slate-50 border-slate-200 text-slate-800 focus:border-[#D4AF37]'
            }`}
          />
        </div>

        <div className="flex items-center gap-2">
          <div className="flex-1">
            <label className={`block text-xs font-semibold mb-2 uppercase tracking-wider ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
              {t.from}
            </label>
            <select
              value={fromCurr}
              onChange={(e) => setFromCurr(e.target.value)}
              className={`w-full text-sm font-bold p-4 rounded-xl outline-none appearance-none border ${
                isDarkMode 
                  ? 'bg-[#0B132B] border-[#3A506B] text-white focus:border-[#D4AF37]' 
                  : 'bg-slate-50 border-slate-200 text-slate-800 focus:border-[#D4AF37]'
              }`}
            >
              {allCurrencies.map(c => (
                <option key={c.code} value={c.code}>{c.code} - {c.name}</option>
              ))}
            </select>
          </div>

          <button
            onClick={handleSwap}
            className={`mt-6 p-4 rounded-full flex-shrink-0 transition-transform hover:rotate-180 ${
              isDarkMode ? 'bg-[#2A3B5C] text-[#D4AF37]' : 'bg-[#D4AF37]/10 text-[#D4AF37]'
            }`}
          >
            <ArrowRightLeft className="w-5 h-5" />
          </button>

          <div className="flex-1">
            <label className={`block text-xs font-semibold mb-2 uppercase tracking-wider ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
              {t.to}
            </label>
            <select
              value={toCurr}
              onChange={(e) => setToCurr(e.target.value)}
              className={`w-full text-sm font-bold p-4 rounded-xl outline-none appearance-none border ${
                isDarkMode 
                  ? 'bg-[#0B132B] border-[#3A506B] text-white focus:border-[#D4AF37]' 
                  : 'bg-slate-50 border-slate-200 text-slate-800 focus:border-[#D4AF37]'
              }`}
            >
              {allCurrencies.map(c => (
                <option key={c.code} value={c.code}>{c.code} - {c.name}</option>
              ))}
            </select>
          </div>
        </div>

        <div className={`mt-6 p-5 rounded-xl border ${isDarkMode ? 'bg-[#0B132B] border-[#3A506B]' : 'bg-slate-50 border-slate-200'}`}>
          <p className={`text-sm mb-1 font-medium ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
            {amount || '0'} {fromCurr} =
          </p>
          <div className="flex items-baseline gap-2">
            <span className={`text-3xl font-black tabular-nums tracking-tight ${isDarkMode ? 'text-[#D4AF37]' : 'text-slate-900'}`}>
              {convertedAmount}
            </span>
            <span className={`text-sm font-bold ${isDarkMode ? 'text-slate-300' : 'text-slate-500'}`}>
              {toCurr}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};
