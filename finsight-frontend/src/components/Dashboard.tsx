'use client';

import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  Coins,
  BarChart3,
  Search,
  Bell,
  User,
  ArrowUpRight,
  ArrowDownRight,
  Globe,
  Clock,
  Settings,
  X,
  Moon,
  CloudOff,
  Sun,
  Check,
  Loader2,
  FileText
} from 'lucide-react';
import { MarketChart } from './MarketChart';
import { AIInsights } from './AIInsights';
import { NewsFeed } from './NewsFeed';
import { AuthModal } from './AuthModal';
import { PriceTicker } from './PriceTicker';
import { EGP_USD_HISTORY, GOLD_HISTORY, EGX30_HISTORY } from '@/lib/market-data';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import { getGlobalReport } from '@/lib/global-report';

const highlightMatch = (text: string, query: string) => {
  if (!query) return text;
  const parts = text.split(new RegExp(`(${query})`, 'gi'));
  return parts.map((part, i) =>
    part.toLowerCase() === query.toLowerCase() ? <strong key={i} className="text-[#D4AF37]">{part}</strong> : part
  );
};

function StockRow({ stock, index, isDarkMode, onClick, language }: { stock: any, index: number, isDarkMode?: boolean, onClick: () => void, language: string }) {
  return (
    <div
      onClick={onClick}
      className={`p-4 transition-colors cursor-pointer group ${isDarkMode ? 'hover:bg-[#2A3B5C]' : 'hover:bg-slate-50'}`}
    >
      <div className="flex items-center justify-between mb-1">
        <div className="flex items-center gap-2">
          <span className={`font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{stock.symbol}</span>
          {index % 3 === 0 && (
            <span className="text-[10px] bg-[#D4AF37]/10 text-[#D4AF37] px-1.5 py-0.5 rounded-full font-bold border border-[#D4AF37]/20 flex items-center gap-1">
              <TrendingUp className="w-2 h-2" /> {language === 'ar' ? 'نمط' : 'Pattern'}
            </span>
          )}
        </div>
        <span className={`font-semibold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{stock.price}</span>
      </div>
      <div className="flex items-center justify-between">
        <span className="text-xs text-slate-400 truncate max-w-[120px]">{stock.name}</span>
        <span className={`text-xs font-bold ${stock.change >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
          {stock.change >= 0 ? '+' : ''}{stock.changePercent}%
        </span>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('overview');
  const [usdAmount, setUsdAmount] = useState(100);
  const [showPatterns, setShowPatterns] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [defaultCategory, setDefaultCategory] = useState('overview');
  const [language, setLanguage] = useState<'en' | 'ar'>('en');

  // Search State
  const [searchQuery, setSearchQuery] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [isSearchOpen, setIsSearchOpen] = useState(false);

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedSearch(searchQuery);
    }, 300);
    return () => clearTimeout(handler);
  }, [searchQuery]);

  const translations = {
    en: {
      marketOverview: 'Market Overview',
      analysis: 'Analysis',
      lastUpdated: 'Last updated',
      cairoTime: 'Cairo Time',
      overview: 'Overview',
      stocks: 'Stocks',
      currencies: 'Currencies',
      metals: 'Metals',
      egpUsd: 'EGP / USD',
      gold24k: 'Gold (24k)',
      egx30: 'EGX 30',
      egp: 'EGP',
      marketPerformance: 'Market Performance',
      egpUsdTrend: 'EGP / USD Trend',
      goldPrice24k: 'Gold Price (24k)',
      gold21k: 'Gold 21K (EGP)',
      cibStock: 'CIB Stock (EGX)',
      topStocks: 'Top EGX Stocks',
      viewAllStocks: 'View All Stocks',
      settings: 'Settings',
      language: 'Language',
      english: 'English',
      arabic: 'Arabic',
      appearance: 'Appearance',
      light: 'Light',
      dark: 'Dark',
      defaultView: 'Default View',
      savePreferences: 'Save Preferences',
      searchPlaceholder: 'Search stocks, currencies...',
      egx30Performance: 'EGX 30 Index Performance',
      allStocks: 'All Egyptian Stocks',
      companies: 'Companies',
      egpUsdExchange: 'EGP / USD Exchange Rate',
      majorCurrencies: 'Major Currencies vs EGP',
      currencyConverter: 'Currency Converter',
      amountUsd: 'Amount USD',
      amountEgp: 'Amount EGP',
      goldPriceEgypt: 'Gold Price (24k) in Egypt',
      egpPerGram: 'EGP per Gram',
      otherMetals: 'Other Metals Market',
      investmentCalculator: 'Investment Calculator',
      investmentAmount: 'Investment Amount (EGP)',
      estimatedShares: 'Estimated Shares',
      totalCost: 'Total Cost',
      stockAnalysis: 'Stock Analysis',
      closeDetails: 'Close Details',
      pattern: 'Pattern',
      globalMarketImpact: 'Global Market Impact',
      globalMarketImpactDesc: 'تؤثر معدلات التضخم العالمية وقرارات الفائدة الأمريكية بشكل مباشر على قيمة الجنيه المصري (EGP).\n\nGlobal inflation and US interest rate decisions directly affect the value of the Egyptian Pound (EGP).',
      readAnalysis: 'Read Analysis',
      analyzing: 'Analyzing...',
      bullish: 'bullish',
      bearish: 'bearish',
      stockMomentum: 'momentum',
      volatility: 'Based on recent EGX market trends, this stock has a volatility index of Medium-Low.',
      investorsWatching: 'Investors are closely watching the upcoming quarterly earnings report.',
      footerText: '© 2026 FinSight-AI Financial Dashboard. Graduation Project Prototype.'
    },
    ar: {
      marketOverview: 'نظرة عامة على السوق',
      analysis: 'تحليل',
      lastUpdated: 'آخر تحديث',
      cairoTime: 'بتوقيت القاهرة',
      overview: 'نظرة عامة',
      stocks: 'الأسهم',
      currencies: 'العملات',
      metals: 'المعادن',
      egpUsd: 'الجنيه / الدولار',
      gold24k: 'الذهب (عيار 24)',
      egx30: 'مؤشر EGX 30',
      egp: 'جنية',
      marketPerformance: 'أداء السوق',
      egpUsdTrend: 'اتجاه الجنيه/الدولار',
      goldPrice24k: 'سعر الذهب (24)',
      gold21k: 'الذهب 21K (جنيه)',
      cibStock: 'سهم CIB (EGX)',
      topStocks: 'أهم أسهم البورصة المصرية',
      viewAllStocks: 'عرض كل الأسهم',
      settings: 'الإعدادات',
      language: 'اللغة',
      english: 'الإنجليزية',
      arabic: 'العربية',
      appearance: 'المظهر',
      light: 'فاتح',
      dark: 'داكن',
      defaultView: 'العرض الافتراضي',
      savePreferences: 'حفظ التفضيلات',
      searchPlaceholder: 'بحث عن أسهم، عملات...',
      egx30Performance: 'أداء مؤشر EGX 30',
      allStocks: 'جميع الأسهم المصرية',
      companies: 'شركات',
      egpUsdExchange: 'سعر صرف الجنيه مقابل الدولار',
      majorCurrencies: 'العملات الرئيسية مقابل الجنيه',
      currencyConverter: 'محول العملات',
      amountUsd: 'المبلغ بالدولار',
      amountEgp: 'المبلغ بالجنيه',
      goldPriceEgypt: 'سعر الذهب (عيار 24) في مصر',
      egpPerGram: 'جنيه للجرام',
      otherMetals: 'سوق المعادن الأخرى',
      investmentCalculator: 'حاسبة الاستثمار',
      investmentAmount: 'مبلغ الاستثمار (جنيه)',
      estimatedShares: 'الأسهم المقدرة',
      totalCost: 'التكلفة الإجمالية',
      stockAnalysis: 'تحليل السهم',
      closeDetails: 'إغلاق التفاصيل',
      pattern: 'نمط',
      globalMarketImpact: 'تأثير السوق العالمي',
      globalMarketImpactDesc: 'تؤثر معدلات التضخم العالمية وقرارات الفائدة الأمريكية بشكل مباشر على قيمة الجنيه المصري (EGP).\n\nGlobal inflation and US interest rate decisions directly affect the value of the Egyptian Pound (EGP).',
      readAnalysis: 'قراءة التحليل',
      analyzing: 'جاري التحليل...',
      bullish: 'صعودي',
      bearish: 'هبوطي',
      stockMomentum: 'زخم',
      volatility: 'بناءً على اتجاهات سوق البورصة المصرية الأخيرة، فإن هذا السهم لديه مؤشر تقلب متوسط منخفض.',
      investorsWatching: 'يراقب المستثمرون عن كثب تقرير الأرباح الربع سنوي القادم.',
      footerText: '© 2026 لوحة بيانات مصر ماركت المالية. نموذج مشروع تخرج.'
    }
  };

  const t = translations[language];

  // Live Data State
  const [liveStats, setLiveStats] = useState<any>(null);
  const [liveNews, setLiveNews] = useState<any[]>([]);
  const [usdHistory, setUsdHistory] = useState<any[]>(EGP_USD_HISTORY);
  const [goldHistory, setGoldHistory] = useState<any[]>(GOLD_HISTORY);
  const [egxHistory, setEgxHistory] = useState<any[]>(EGX30_HISTORY);
  const [isLoadingLive, setIsLoadingLive] = useState(true);
  const [isOffline, setIsOffline] = useState(false);
  const [lastUpdatedTime, setLastUpdatedTime] = useState<Date | null>(null);
  const previousPricesRef = useRef<Record<string, number>>({});
  const [priceAlert, setPriceAlert] = useState<{ label: string; change: string; isUp: boolean } | null>(null);

  // Global Analysis State
  const [isAnalysisModalOpen, setIsAnalysisModalOpen] = useState(false);
  const [globalAnalysis, setGlobalAnalysis] = useState<string | null>(null);
  const [isAnalyzingGlobal, setIsAnalyzingGlobal] = useState(false);

  // Stock Detail State
  const [selectedStock, setSelectedStock] = useState<any>(null);
  const [investmentAmount, setInvestmentAmount] = useState<number>(1000);
  const [shareCount, setShareCount] = useState<number>(0);
  const [chartRange, setChartRange] = useState<string>('1M');

  // Auth State
  const [isAuthOpen, setIsAuthOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState<any>(null);

  const egpRate = liveStats?.egpRate || 48.50;

  const generateDynamicHistory = useCallback((currentPrice: number, baseHistory: any[]) => {
    if (!currentPrice || isNaN(currentPrice)) return baseHistory;
    const newHistory = [...baseHistory];
    const lastIndex = newHistory.length - 1;
    if (lastIndex >= 0) {
      newHistory[lastIndex] = {
        ...newHistory[lastIndex],
        price: Number(currentPrice.toFixed(2)),
      };
    }
    return newHistory;
  }, []);

  const dynamicUsdHistory = useMemo(
    () => generateDynamicHistory(liveStats?.egpRate, usdHistory),
    [liveStats?.egpRate, usdHistory, generateDynamicHistory]
  );
  const dynamicGoldHistory = useMemo(
    () => generateDynamicHistory(liveStats?.goldPrices?.["24k"], goldHistory),
    [liveStats?.goldPrices?.["24k"], goldHistory, generateDynamicHistory]
  );
  const dynamicEgxHistory = useMemo(
    () => generateDynamicHistory(liveStats?.egx30Value || liveStats?.stocks?.[0]?.price, egxHistory),
    [liveStats?.egx30Value, liveStats?.stocks, egxHistory, generateDynamicHistory]
  );

  const getCurrChange = (code: string) => liveStats?.currencyChanges?.[code] ?? 0;
  const getGoldChange = (key: string) => liveStats?.goldChanges?.[key] ?? 0;

  const tickerItems = useMemo(() => [
    { label: 'USD/EGP', value: liveStats?.egpRate?.toFixed(2) ?? '48.50', change: getCurrChange('USD') },
    { label: language === 'ar' ? 'ذهب 24K' : 'Gold 24K', value: liveStats?.goldPrices?.["24k"]?.toLocaleString() ?? '3,200', unit: language === 'ar' ? 'جنيه' : 'EGP', change: getGoldChange('24k') },
    { label: language === 'ar' ? 'ذهب 21K' : 'Gold 21K', value: liveStats?.goldPrices?.["21k"]?.toLocaleString() ?? '2,800', unit: language === 'ar' ? 'جنيه' : 'EGP', change: getGoldChange('21k') },
    { label: language === 'ar' ? 'الجنيه الذهب' : 'Gold Pound', value: liveStats?.goldPrices?.['pound']?.toLocaleString() ?? '22,400', unit: language === 'ar' ? 'جنيه' : 'EGP', change: getGoldChange('pound') },
    { label: 'EUR/EGP', value: liveStats?.otherCurrencies?.find((c: any) => c.code === 'EUR')?.rate?.toFixed(2) ?? '52.80', change: getCurrChange('EUR') },
    { label: 'GBP/EGP', value: liveStats?.otherCurrencies?.find((c: any) => c.code === 'GBP')?.rate?.toFixed(2) ?? '61.20', change: getCurrChange('GBP') },
    { label: 'SAR/EGP', value: liveStats?.otherCurrencies?.find((c: any) => c.code === 'SAR')?.rate?.toFixed(2) ?? '12.93', change: getCurrChange('SAR') },
    { label: 'AED/EGP', value: liveStats?.otherCurrencies?.find((c: any) => c.code === 'AED')?.rate?.toFixed(2) ?? '13.89', change: getCurrChange('AED') },
    { label: 'KWD/EGP', value: liveStats?.otherCurrencies?.find((c: any) => c.code === 'KWD')?.rate?.toFixed(2) ?? '166.50', change: getCurrChange('KWD') },
    { label: 'CHF/EGP', value: liveStats?.otherCurrencies?.find((c: any) => c.code === 'CHF')?.rate?.toFixed(2) ?? '57.30', change: getCurrChange('CHF') },
  ], [liveStats, language]);
  const currentStocks = liveStats?.stocks || [];

  useEffect(() => {
    try {
      const savedSettings = localStorage.getItem('finsight_settings');
      if (savedSettings) {
        const s = JSON.parse(savedSettings);
        if (s.language) setLanguage(s.language);
        if (s.isDarkMode !== undefined) setIsDarkMode(s.isDarkMode);
        if (s.defaultCategory) setDefaultCategory(s.defaultCategory);
      }
      const savedUser = localStorage.getItem('finsight_user');
      if (savedUser) setCurrentUser(JSON.parse(savedUser));
    } catch { /* ignore */ }
    fetchLiveData();
    const intervalId = setInterval(() => {
      fetchLiveData();
    }, 30000);
    return () => clearInterval(intervalId);
  }, []);

  useEffect(() => {
    if (selectedStock) {
      const price = typeof selectedStock.price === 'string'
        ? parseFloat(selectedStock.price.replace(/,/g, ''))
        : selectedStock.price;
      setShareCount(Number((investmentAmount / price).toFixed(2)));
    }
  }, [investmentAmount, selectedStock]);

  const fetchHistory = async (symbol: string) => {
    try {
      const res = await fetch(`/api/market/history/${symbol}?days=30`);
      if (res.ok) {
        const data = await res.json();
        if (data.data && data.data.length > 0) {
          return data.data.map((d: any) => ({
            date: new Date(d.price_date).toLocaleDateString('en-US', { day: 'numeric', month: 'short' }),
            price: d.close_price
          }));
        }
      }
    } catch (e) {
      console.error(`Failed to fetch history for ${symbol}`);
    }
    return null;
  };

  const fetchLiveData = async () => {
    if (!liveStats) setIsLoadingLive(true);

    // Fallback/Mock Data structure
    const loadMockData = () => {
      setLiveStats({
        egpRate: 48.50,
        egpRateChange: 0,
        goldPrices: { "24k": 3200, "21k": 2800, "18k": 2400, "14k": 1867, "9k": 1200, "pound": 22400, "ounce": 0, "ounce_egp": 0 },
        goldChanges: {},
        currencyChanges: {},
        stocks: [{ symbol: 'COMI.CA', price: 82.50, changePercent: 0, name: 'CIB', change: 0 }],
        otherCurrencies: [{ code: 'EUR', name: 'Euro', rate: 52.80, change: 0 }],
        otherMetals: [{ name: 'Silver', symbol: 'SILVER', price: 1500, change: 0, unit: 'كيلو' }],
        egx30Value: 28000
      });
      setLiveNews([]);
      setUsdHistory(EGP_USD_HISTORY);
      setGoldHistory(GOLD_HISTORY);
      setEgxHistory(EGX30_HISTORY);
      setLastUpdatedTime(new Date());
    };

    try {
      const response = await fetch(`/api/market/latest`);

      if (!response.ok) {
        // Silently catch the error, do NOT throw it
        throw new Error("API not ok");
      }

      setIsOffline(false);
      const dataRaw = await response.json();
      const marketList = dataRaw.data || [];

      const newsResponse = await fetch(`/api/news`);
      const newsRaw = newsResponse.ok ? await newsResponse.json() : { data: [] };
      const newsList = newsRaw.data || [];

      const [usdHistRes, goldHistRes, stockHistRes] = await Promise.all([
        fetchHistory('USD_EGP'),
        fetchHistory('GOLD_24K'),
        fetchHistory('COMI.CA')
      ]);

      if (usdHistRes) setUsdHistory(usdHistRes);
      if (goldHistRes) setGoldHistory(goldHistRes);
      if (stockHistRes) setEgxHistory(stockHistRes);

      let egpRate = 48.50;
      let egpRateChange = 0;
      const goldPrices: Record<string, number> = { "24k": 3200, "21k": 2800, "18k": 2400, "14k": 1867, "9k": 1200, "pound": 22400, "ounce": 0, "ounce_egp": 0 };
      const goldChanges: Record<string, number> = {};
      const currencyChanges: Record<string, number> = {};
      const stocks: any[] = [];
      const otherCurrencies: any[] = [];
      const otherMetals: any[] = [];

      marketList.forEach((item: any) => {
        const type = (item.asset_type || '').toLowerCase();
        const chgPct = item.change_percent || 0;
        if (type === 'currency' && item.symbol === 'USD_EGP') {
          egpRate = item.close_price;
          egpRateChange = chgPct;
          currencyChanges['USD'] = chgPct;
        } else if (type === 'currency' && item.symbol !== 'USD_EGP') {
          const code = item.symbol.replace('_EGP', '');
          otherCurrencies.push({ code, name: item.name_ar || item.name_en, rate: item.close_price, change: chgPct });
          currencyChanges[code] = chgPct;
        } else if (type === 'gold') {
          const sym = item.symbol;
          if (sym === 'GOLD_24K') { goldPrices['24k'] = item.close_price; goldChanges['24k'] = chgPct; }
          if (sym === 'GOLD_21K') { goldPrices['21k'] = item.close_price; goldChanges['21k'] = chgPct; }
          if (sym === 'GOLD_18K') { goldPrices['18k'] = item.close_price; goldChanges['18k'] = chgPct; }
          if (sym === 'GOLD_14K') { goldPrices['14k'] = item.close_price; goldChanges['14k'] = chgPct; }
          if (sym === 'GOLD_9K') { goldPrices['9k'] = item.close_price; goldChanges['9k'] = chgPct; }
          if (sym === 'GOLD_POUND') { goldPrices['pound'] = item.close_price; goldChanges['pound'] = chgPct; }
          if (sym === 'GOLD_OUNCE') { goldPrices['ounce'] = item.close_price; goldChanges['ounce'] = chgPct; }
          if (sym === 'GOLD_OUNCE_EGP') { goldPrices['ounce_egp'] = item.close_price; goldChanges['ounce_egp'] = chgPct; }
        } else if (type === 'stock') {
          stocks.push({ symbol: item.symbol, price: item.close_price, changePercent: chgPct, name: item.name_ar || item.name_en, change: item.change_amount || 0 });
        } else if (type === 'metal') {
          const priceEgpPerKg = item.close_price || 0;
          const rawName = (item.name_en || item.symbol || '').split('_')[0];
          const capitalizedName = rawName.charAt(0).toUpperCase() + rawName.slice(1).toLowerCase();
          otherMetals.push({ name: capitalizedName, symbol: item.symbol, priceUsd: null, price: Math.round(priceEgpPerKg), unit: 'كيلو', change: chgPct });
        }
      });

      const structuredData = {
        egpRate,
        egpRateChange,
        goldPrices,
        goldChanges,
        currencyChanges,
        stocks,
        otherCurrencies,
        otherMetals,
        egx30Value: stockHistRes ? stockHistRes[stockHistRes.length - 1]?.price : null
      };

      const ALERT_THRESHOLD = 0.005;
      const keyPrices: Record<string, { price: number; label: string }> = {
        'USD_EGP': { price: egpRate, label: language === 'ar' ? 'الدولار الأمريكي' : 'USD/EGP' },
        'GOLD_21K': { price: goldPrices['21k'], label: language === 'ar' ? 'ذهب عيار 21' : 'Gold 21K' },
      };

      if (Object.keys(previousPricesRef.current).length > 0) {
        for (const [key, { price, label }] of Object.entries(keyPrices)) {
          const prev = previousPricesRef.current[key];
          if (prev && price) {
            const changePct = Math.abs((price - prev) / prev);
            if (changePct > ALERT_THRESHOLD) {
              const isUp = price > prev;
              const pct = ((price - prev) / prev * 100).toFixed(2);
              setPriceAlert({ label, change: `${isUp ? '+' : ''}${pct}%`, isUp });
              setTimeout(() => setPriceAlert(null), 5000);
              break;
            }
          }
        }
      }

      previousPricesRef.current = {
        'USD_EGP': egpRate,
        'GOLD_21K': goldPrices['21k'],
      };

      setLiveStats(structuredData);

      const now = new Date();
      setLastUpdatedTime(now);
      setLiveNews(newsList);

      localStorage.setItem('finsight_last_market_data', JSON.stringify({
        stats: structuredData,
        news: newsList,
        usdHistory: usdHistRes,
        goldHistory: goldHistRes,
        egxHistory: stockHistRes,
        timestamp: now.toISOString()
      }));

    } catch (error) {
      // Offline / Error logic - NO THROWING!
      console.warn('Backend unavailable, switching to offline mode.');
      setIsOffline(true);
      const cached = localStorage.getItem('finsight_last_market_data');
      let loadedFromCache = false;

      if (cached) {
        try {
          const parsed = JSON.parse(cached);
          if (parsed.stats) {
            setLiveStats(parsed.stats);
            loadedFromCache = true;
          }
          if (parsed.news) setLiveNews(parsed.news);
          if (parsed.timestamp) setLastUpdatedTime(new Date(parsed.timestamp));
          if (parsed.usdHistory) setUsdHistory(parsed.usdHistory);
          if (parsed.goldHistory) setGoldHistory(parsed.goldHistory);
          if (parsed.egxHistory) setEgxHistory(parsed.egxHistory);
        } catch (e) {
          console.error("Failed to parse cached data");
        }
      }

      if (!loadedFromCache) {
        loadMockData();
      }
    } finally {
      setIsLoadingLive(false);
    }
  };

  const fetchGlobalAnalysis = async () => {
    setIsAnalysisModalOpen(true);
    if (globalAnalysis) return;

    setIsAnalyzingGlobal(true);
    try {
      await new Promise(resolve => setTimeout(resolve, 2000));
      const simulatedReport = getGlobalReport();
      setGlobalAnalysis(simulatedReport);
    } catch (error) {
      setGlobalAnalysis('Failed to generate analysis. Please try again.');
    } finally {
      setIsAnalyzingGlobal(false);
    }
  };

  const goldChangeVal = liveStats?.goldChanges?.['21k'] ?? 0;
  const usdChangeVal = liveStats?.egpRateChange ?? 0;
  const cibStock = liveStats?.stocks?.find((s: any) => s.symbol === 'COMI.CA');
  const cibChangeVal = cibStock?.changePercent ?? 0;

  const stats = [
    {
      id: 'metals',
      label: t.gold21k,
      value: liveStats?.goldPrices?.["21k"]?.toLocaleString() || '3,200',
      change: `${goldChangeVal >= 0 ? '+' : ''}${goldChangeVal.toFixed(2)}%`,
      isUp: goldChangeVal >= 0,
      icon: Coins,
      color: 'text-[#D4AF37]',
      bg: 'bg-[#D4AF37]/10'
    },
    {
      id: 'currencies',
      label: t.egpUsdExchange,
      value: liveStats?.egpRate?.toFixed(2) || '48.50',
      change: `${usdChangeVal >= 0 ? '+' : ''}${usdChangeVal.toFixed(2)}%`,
      isUp: usdChangeVal >= 0,
      icon: DollarSign,
      color: 'text-[#D4AF37]',
      bg: 'bg-[#D4AF37]/10'
    },
    {
      id: 'stocks',
      label: t.cibStock,
      value: cibStock?.price?.toLocaleString() || '82.50',
      change: `${cibChangeVal >= 0 ? '+' : ''}${cibChangeVal.toFixed(2)}%`,
      isUp: cibChangeVal >= 0,
      icon: BarChart3,
      color: 'text-[#D4AF37]',
      bg: 'bg-[#D4AF37]/10'
    },
  ];

  const renderContent = () => {
    const viewToRender = activeTab === 'overview' ? defaultCategory : activeTab;

    switch (viewToRender) {
      case 'stocks':
        return (
          <div className="space-y-8">
            <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
              <h2 className={`text-xl font-bold mb-6 ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.egx30Performance}</h2>
              {dynamicEgxHistory && dynamicEgxHistory.length > 0 && (
                <div style={{ width: '100%', height: '300px', minHeight: '300px' }}>
                  <MarketChart
                    data={dynamicEgxHistory}
                    color="#4f46e5"
                    title={`${t.egx30} Trend`}
                    showPattern={showPatterns}
                    isDarkMode={isDarkMode}
                    language={language}
                    currentRange={chartRange}
                    onRangeChange={setChartRange}
                  />
                </div>
              )}
            </div>
            <div className={`rounded-2xl shadow-sm border overflow-hidden transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
              <div className={`p-6 border-b flex justify-between items-center ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-50'}`}>
                <h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.allStocks}</h2>
                <span className="text-sm text-slate-500">{currentStocks.length} {t.companies}</span>
              </div>
              <div className={`grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x ${isDarkMode ? 'divide-[#3A506B]' : 'divide-slate-50'}`}>
                <div className={`divide-y ${isDarkMode ? 'divide-[#3A506B]' : 'divide-slate-50'}`}>
                  {currentStocks.slice(0, Math.ceil(currentStocks.length / 2)).map((stock: any, i: number) => (
                    <StockRow key={stock.symbol} stock={stock} index={i} isDarkMode={isDarkMode} onClick={() => setSelectedStock(stock)} language={language} />
                  ))}
                </div>
                <div className={`divide-y ${isDarkMode ? 'divide-[#3A506B]' : 'divide-slate-50'}`}>
                  {currentStocks.slice(Math.ceil(currentStocks.length / 2)).map((stock: any, i: number) => (
                    <StockRow key={stock.symbol} stock={stock} index={i + Math.ceil(currentStocks.length / 2)} isDarkMode={isDarkMode} onClick={() => setSelectedStock(stock)} language={language} />
                  ))}
                </div>
              </div>
            </div>
          </div>
        );
      case 'currencies':
        return (
          <div className="space-y-8">
            <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
              <h2 className={`text-xl font-bold mb-6 ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.egpUsdExchange}</h2>
              {dynamicUsdHistory && dynamicUsdHistory.length > 0 && (
                <div style={{ width: '100%', height: '300px', minHeight: '300px' }}>
                  <MarketChart
                    data={dynamicUsdHistory}
                    color="#10b981"
                    title={t.egpUsdTrend}
                    showPattern={showPatterns}
                    isDarkMode={isDarkMode}
                    language={language}
                    currentRange={chartRange}
                    onRangeChange={setChartRange}
                  />
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              <div className="lg:col-span-2">
                <div className={`rounded-2xl shadow-sm border overflow-hidden transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
                  <div className={`p-6 border-b ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-50'}`}>
                    <h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.majorCurrencies}</h2>
                  </div>
                  {(() => {
                    const CURRENCY_ARABIC: Record<string, string> = {
                      USD: 'دولار أمريكي', EUR: 'يورو', GBP: 'جنيه إسترليني', SAR: 'ريال سعودي',
                      AED: 'درهم إماراتي', KWD: 'دينار كويتي', JPY: 'ين ياباني', CHF: 'فرنك سويسري',
                      CAD: 'دولار كندي', TRY: 'ليرة تركية',
                    };
                    const PRIORITY_ORDER = ['USD', 'EUR', 'GBP', 'SAR', 'AED', 'KWD', 'JPY', 'CHF', 'CAD', 'TRY'];
                    const allCurrencies: any[] = liveStats?.otherCurrencies || [];
                    const sorted = [
                      ...PRIORITY_ORDER.map(code => allCurrencies.find((c: any) => c.code === code)).filter(Boolean),
                      ...allCurrencies.filter((c: any) => !PRIORITY_ORDER.includes(c.code)),
                    ].slice(0, 10);
                    return (
                      <div className="overflow-y-auto max-h-72 grid grid-cols-2 divide-x divide-y-0 divide-[#3A506B]">
                        {sorted.map((curr: any) => (
                          <div key={curr.code} className={`p-4 flex items-center justify-between border-b transition-colors ${isDarkMode ? 'border-[#3A506B] hover:bg-[#2A3B5C]/60' : 'border-slate-100 hover:bg-slate-50'}`}>
                            <div className="flex items-center gap-2">
                              <div className={`w-8 h-8 rounded-lg flex items-center justify-center font-bold text-[10px] flex-shrink-0 ${isDarkMode ? 'bg-[#2A3B5C] text-[#D4AF37]' : 'bg-[#D4AF37]/10 text-[#D4AF37]'}`}>
                                {curr.code}
                              </div>
                              <div>
                                <p className={`font-bold text-sm leading-tight ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{curr.code}</p>
                                <p className="text-[10px] text-slate-500 leading-tight">{language === 'ar' ? (CURRENCY_ARABIC[curr.code] || curr.name) : curr.name}</p>
                              </div>
                            </div>
                            <div className="text-right flex-shrink-0">
                              <p className={`font-bold tabular-nums ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{curr.rate?.toFixed(2)}</p>
                              <p className="text-[10px] text-slate-400">{t.egp}</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    );
                  })()}
                </div>
              </div>

              <div className={`p-6 rounded-2xl shadow-sm border transition-colors h-fit ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
                <h3 className={`font-bold mb-4 ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.currencyConverter}</h3>
                <div className="space-y-4">
                  <div>
                    <label className="text-xs font-bold text-slate-400 uppercase">{t.amountUsd}</label>
                    <input
                      type="number"
                      value={usdAmount}
                      onChange={(e) => setUsdAmount(Number(e.target.value))}
                      className={`w-full mt-1 p-3 border-none rounded-xl focus:ring-2 focus:ring-[#D4AF37] outline-none ${isDarkMode ? 'bg-[#2A3B5C] text-white' : 'bg-slate-50 text-slate-900'}`}
                    />
                  </div>
                  <div className="flex justify-center">
                    <div className={`p-2 rounded-full text-[#D4AF37] ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-[#D4AF37]/10'}`}>
                      <TrendingDown className="w-4 h-4 rotate-90" />
                    </div>
                  </div>
                  <div>
                    <label className="text-xs font-bold text-slate-400 uppercase">{t.amountEgp}</label>
                    <div className={`w-full mt-1 p-3 border-none rounded-xl font-bold ${isDarkMode ? 'bg-[#2A3B5C] text-[#D4AF37]' : 'bg-slate-100 text-slate-700'}`}>
                      {(usdAmount * egpRate).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      case 'metals':
        return (
          <div className="space-y-8">
            <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
              <h2 className={`text-xl font-bold mb-6 ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.goldPriceEgypt}</h2>
              {dynamicGoldHistory && dynamicGoldHistory.length > 0 && (
                <div style={{ width: '100%', height: '300px', minHeight: '300px' }}>
                  <MarketChart
                    data={dynamicGoldHistory}
                    color="#f59e0b"
                    title={t.egpPerGram}
                    showPattern={showPatterns}
                    isDarkMode={isDarkMode}
                    language={language}
                    currentRange={chartRange}
                    onRangeChange={setChartRange}
                  />
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {[
                { caliber: '24k', price: liveStats?.goldPrices?.["24k"]?.toLocaleString() || '3,200' },
                { caliber: '21k', price: liveStats?.goldPrices?.["21k"]?.toLocaleString() || '2,800' },
                { caliber: '18k', price: liveStats?.goldPrices?.["18k"]?.toLocaleString() || '2,400' },
              ].map((item) => (
                <div key={item.caliber} className={`p-6 rounded-2xl shadow-sm border text-center transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
                  <p className="text-slate-400 text-xs font-bold uppercase mb-1">{t.gold24k.replace('24k', item.caliber)}</p>
                  <h4 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{item.price} <span className="text-sm font-normal text-slate-400">{t.egp}</span></h4>
                </div>
              ))}
            </div>

            <div className={`rounded-2xl shadow-sm border overflow-hidden transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
              <div className={`p-6 border-b ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-50'}`}>
                <h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.otherMetals}</h2>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
                {(liveStats?.otherMetals || []).map((metal: any) => {
                  const metalNames: Record<string, string> = {
                    'Silver': language === 'ar' ? 'فضة' : 'Silver',
                    'Platinum': language === 'ar' ? 'بلاتين' : 'Platinum',
                    'Palladium': language === 'ar' ? 'بلاديوم' : 'Palladium',
                    'Copper': language === 'ar' ? 'نحاس' : 'Copper',
                    'Aluminum': language === 'ar' ? 'ألومنيوم' : 'Aluminum',
                  };
                  const displayName = metalNames[metal.name] || metal.name;
                  return (
                    <div key={metal.name} className={`p-6 border-r border-b ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-100'}`}>
                      <p className="text-slate-400 text-xs font-bold uppercase tracking-wider mb-2">{displayName}</p>
                      <h4 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                        {metal.price?.toLocaleString()}
                        <span className="text-sm font-normal text-slate-400 ml-1">{language === 'ar' ? 'جنيه / كيلو' : 'EGP / kg'}</span>
                      </h4>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        );
      default:
        return (
          <div className="space-y-8">
            <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
              <div className="flex items-center justify-between mb-6">
                <h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.marketPerformance}</h2>
                <div className="flex items-center gap-2 text-xs font-medium text-slate-400">
                  <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-[#D4AF37]"></span> {t.egx30}</span>
                </div>
              </div>
              {dynamicEgxHistory && dynamicEgxHistory.length > 0 && (
                <div style={{ width: '100%', height: '300px', minHeight: '300px' }}>
                  <MarketChart
                    data={dynamicEgxHistory}
                    color="#4f46e5"
                    showPattern={showPatterns}
                    isDarkMode={isDarkMode}
                    language={language}
                    currentRange={chartRange}
                    onRangeChange={setChartRange}
                  />
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
                <h3 className="text-sm font-semibold text-slate-500 mb-4 uppercase tracking-wider">{t.egpUsdTrend}</h3>
                {dynamicUsdHistory && dynamicUsdHistory.length > 0 && (
                  <div style={{ width: '100%', height: '300px', minHeight: '300px' }}>
                    <MarketChart
                      data={dynamicUsdHistory}
                      color="#10b981"
                      showPattern={showPatterns}
                      isDarkMode={isDarkMode}
                      language={language}
                      currentRange={chartRange}
                      onRangeChange={setChartRange}
                    />
                  </div>
                )}
              </div>
              <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
                <h3 className="text-sm font-semibold text-slate-500 mb-4 uppercase tracking-wider">{t.goldPrice24k}</h3>
                {dynamicGoldHistory && dynamicGoldHistory.length > 0 && (
                  <div style={{ width: '100%', height: '300px', minHeight: '300px' }}>
                    <MarketChart
                      data={dynamicGoldHistory}
                      color="#f59e0b"
                      showPattern={showPatterns}
                      isDarkMode={isDarkMode}
                      language={language}
                      currentRange={chartRange}
                      onRangeChange={setChartRange}
                    />
                  </div>
                )}
              </div>
            </div>

            <AIInsights
              marketData={{
                egpRate: liveStats?.egpRate,
                goldPrice24k: liveStats?.goldPrices?.["24k"],
                egx30Value: liveStats?.egx30Value,
                egp: dynamicUsdHistory,
                gold: dynamicGoldHistory,
                egx: dynamicEgxHistory
              }}
              onAnalysisComplete={() => setShowPatterns(true)}
              isDarkMode={isDarkMode}
              language={language}
            />
          </div>
        );
    }
  };

  return (
    <div className={`min-h-screen flex flex-col transition-colors duration-500 ${isDarkMode ? 'dark bg-[#0B132B] text-slate-100' : 'bg-slate-50 text-slate-900'}`} dir={language === 'ar' ? 'rtl' : 'ltr'}>
      <PriceTicker items={tickerItems} isDarkMode={isDarkMode} />

      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        isDarkMode={isDarkMode}
        language={language}
        onLoginSuccess={(user, token) => {
          setCurrentUser(user);
          localStorage.setItem('finsight_token', token);
          setIsAuthOpen(false);
        }}
      />

      <AnimatePresence>
        {priceAlert && (
          <motion.div
            initial={{ opacity: 0, y: -60, x: '50%' }}
            animate={{ opacity: 1, y: 16, x: '50%' }}
            exit={{ opacity: 0, y: -60 }}
            className={`fixed top-0 right-1/2 z-50 flex items-center gap-3 px-5 py-3 rounded-2xl shadow-2xl border font-semibold text-sm ${priceAlert.isUp ? 'bg-emerald-600 border-emerald-500 text-white' : 'bg-rose-600 border-rose-500 text-white'
              }`}
          >
            {priceAlert.isUp ? <ArrowUpRight className="w-4 h-4" /> : <ArrowDownRight className="w-4 h-4" />}
            <span>{priceAlert.label}</span>
            <span className="font-bold">{priceAlert.change}</span>
          </motion.div>
        )}
      </AnimatePresence>

      <header className={`border-b sticky top-0 z-10 transition-colors duration-500 ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-200'}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 bg-[#D4AF37] rounded-xl flex items-center justify-center">
              <TrendingUp className="text-white w-6 h-6" />
            </div>
            <span className={`text-xl font-bold tracking-tight ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>FinSight-AI</span>
          </div>

          <div className={`relative hidden md:flex items-center rounded-full px-4 py-2 w-96 transition-colors z-50 ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-100'}`}>
            <Search className={`w-4 h-4 text-slate-400 ${language === 'ar' ? 'ml-2' : 'mr-2'}`} />
            <input
              type="text"
              placeholder={t.searchPlaceholder}
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setIsSearchOpen(true); }}
              onFocus={() => setIsSearchOpen(true)}
              onBlur={() => setTimeout(() => setIsSearchOpen(false), 200)}
              className="bg-transparent border-none focus:ring-0 text-sm w-full outline-none"
            />
            <AnimatePresence>
              {isSearchOpen && debouncedSearch && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 10 }}
                  className={`absolute top-full mt-2 left-0 w-full rounded-2xl shadow-xl border overflow-hidden ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}
                >
                  <div className="max-h-64 overflow-y-auto py-2">
                    {(() => {
                      const results = currentStocks.filter((s: any) => s.name.toLowerCase().includes(debouncedSearch.toLowerCase()) || s.symbol.toLowerCase().includes(debouncedSearch.toLowerCase()));
                      if (results.length === 0) return <div className="px-4 py-3 text-sm text-slate-500 text-center">No results found</div>;
                      return results.slice(0, 5).map((stock: any) => (
                        <div key={stock.symbol} onClick={() => { setSelectedStock(stock); setIsSearchOpen(false); setSearchQuery(''); setActiveTab('stocks'); }} className={`px-4 py-3 cursor-pointer flex justify-between items-center transition-colors ${isDarkMode ? 'hover:bg-[#2A3B5C]' : 'hover:bg-slate-50'}`}>
                          <div>
                            <p className={`font-bold text-sm ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{highlightMatch(stock.symbol, debouncedSearch)}</p>
                            <p className={`text-xs truncate max-w-[200px] ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>{highlightMatch(stock.name, debouncedSearch)}</p>
                          </div>
                          <span className={`text-xs font-bold ${stock.change >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>{stock.price}</span>
                        </div>
                      ));
                    })()}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          <div className="flex items-center gap-2 md:gap-4">
            <button onClick={() => setIsSettingsOpen(true)} className={`flex items-center gap-2 px-3 py-1.5 rounded-xl transition-all ${isDarkMode ? 'bg-[#2A3B5C] text-[#D4AF37] hover:bg-slate-700' : 'bg-[#D4AF37]/10 text-[#D4AF37] hover:bg-[#D4AF37]/20'}`}>
              <Settings className="w-5 h-5 animate-[spin_4s_linear_infinite]" />
              <span className="text-xs font-bold hidden sm:block">{t.settings}</span>
            </button>
            <button className={`p-2 rounded-full transition-colors relative ${isDarkMode ? 'text-slate-400 hover:bg-[#2A3B5C]' : 'text-slate-500 hover:bg-slate-100'}`}>
              <Bell className={`w-5 h-5 transition-colors ${priceAlert ? 'animate-bounce text-[#D4AF37]' : ''}`} />
              {priceAlert && <span className={`absolute top-1.5 ${language === 'ar' ? 'left-1.5' : 'right-1.5'} w-2 h-2 bg-red-500 rounded-full border-2 border-white animate-pulse`}></span>}
            </button>
            {currentUser ? (
              <a href="/profile" className={`flex items-center gap-2 px-3 py-1.5 rounded-xl transition-all text-sm font-semibold ${isDarkMode ? 'bg-[#2A3B5C] text-white hover:bg-[#3A506B]' : 'bg-slate-100 text-slate-800 hover:bg-slate-200'}`}>
                <div className="w-6 h-6 rounded-full bg-[#D4AF37] flex items-center justify-center text-white text-xs font-bold">
                  {currentUser.full_name?.charAt(0).toUpperCase()}
                </div>
                <span className="hidden sm:block max-w-[100px] truncate">{currentUser.full_name?.split(' ')[0]}</span>
              </a>
            ) : (
              <div className={`w-8 h-8 rounded-full flex items-center justify-center cursor-pointer transition-colors ${isDarkMode ? 'bg-[#2A3B5C] hover:bg-[#3A506B]' : 'bg-slate-200 hover:bg-slate-300'}`} onClick={() => setIsAuthOpen(true)}>
                <User className="w-5 h-5 text-slate-500" />
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full">
        <div className="mb-8 flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h1 className={`text-3xl font-bold capitalize flex items-center gap-3 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
              {activeTab === 'overview' ? t.marketOverview : `${t[activeTab as keyof typeof t]} ${t.analysis}`}
              {isOffline ? (
                <span className="text-xs bg-[#1C2541] text-slate-300 px-2 py-1 rounded-full border border-[#3A506B] flex items-center gap-1 font-bold shadow-sm">
                  <CloudOff className="w-3 h-3" /> Offline Mode
                </span>
              ) : (
                <span className="text-xs bg-emerald-100 text-emerald-600 px-2 py-1 rounded-full border border-emerald-200 flex items-center gap-1 font-bold shadow-sm">
                  <div className="w-1.5 h-1.5 rounded-full bg-emerald-600 animate-pulse"></div> Live
                </span>
              )}
            </h1>
            <p className="text-slate-500 mt-1 flex items-center gap-2" suppressHydrationWarning>
              <Clock className="w-4 h-4" />
              <span suppressHydrationWarning>{t.lastUpdated}: {lastUpdatedTime ? lastUpdatedTime.toLocaleTimeString(language === 'ar' ? 'ar-EG' : 'en-US') : '--:--:--'} ({t.cairoTime})</span>
            </p>
          </div>
          <div className={`flex p-1 rounded-xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-200'}`}>
            {['Overview', 'Stocks', 'Currencies', 'Metals'].map((tab) => (
              <button key={tab} onClick={() => setActiveTab(tab.toLowerCase())} className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${activeTab === tab.toLowerCase() ? 'bg-[#D4AF37] text-white shadow-md' : `${isDarkMode ? 'text-slate-400 hover:bg-[#2A3B5C]' : 'text-slate-600 hover:bg-slate-50'}`}`}>
                {t[tab.toLowerCase() as keyof typeof t]}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {stats.map((stat, i) => (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }} key={stat.label} onClick={() => setActiveTab(stat.id)} className={`p-6 rounded-2xl shadow-sm border transition-all cursor-pointer group ${activeTab === stat.id ? `ring-2 ${isDarkMode ? 'bg-[#1C2541] border-[#D4AF37] ring-[#D4AF37]/20' : 'bg-white border-indigo-600 ring-[#D4AF37]/20'}` : `${isDarkMode ? 'bg-[#1C2541] border-[#3A506B] hover:border-[#4A607B]' : 'bg-white border-slate-100 hover:border-[#D4AF37]/40'}`}`}>
              <div className="flex items-center justify-between mb-4">
                <div className={`p-3 ${stat.bg} rounded-xl`}><stat.icon className={`w-6 h-6 ${stat.color}`} /></div>
                <div className={`flex items-center gap-1 text-sm font-bold ${stat.isUp ? 'text-emerald-600' : 'text-rose-600'}`}>
                  {stat.isUp ? <ArrowUpRight className="w-4 h-4" /> : <ArrowDownRight className="w-4 h-4" />} {stat.change}
                </div>
              </div>
              <p className="text-slate-500 text-sm font-medium">{stat.label}</p>
              <h3 className={`text-2xl font-bold mt-1 ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{stat.value} <span className="text-sm font-normal text-slate-400">{t.egp}</span></h3>
            </motion.div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">{renderContent()}</div>
          <div className="space-y-8">
            {activeTab !== 'stocks' && (
              <div className={`rounded-2xl shadow-sm border overflow-hidden transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
                <div className={`p-6 border-b ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-50'}`}><h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.topStocks}</h2></div>
                <div className={`divide-y ${isDarkMode ? 'divide-[#3A506B]' : 'divide-slate-50'}`}>
                  {currentStocks.length > 0 ? currentStocks.slice(0, 5).map((stock: any, i: number) => <StockRow key={stock.symbol} stock={stock} index={i} isDarkMode={isDarkMode} onClick={() => setSelectedStock(stock)} language={language} />) : <p className={`p-4 text-center text-sm ${isDarkMode ? 'text-slate-500' : 'text-slate-400'}`}>Loading stocks...</p>}
                </div>
                <div className={`p-4 text-center ${isDarkMode ? 'bg-[#2A3B5C]/50' : 'bg-slate-50'}`}>
                  <button onClick={() => setActiveTab('stocks')} className="text-sm font-semibold text-[#D4AF37] hover:text-[#C5A017]">{t.viewAllStocks}</button>
                </div>
              </div>
            )}
            <NewsFeed isDarkMode={isDarkMode} news={liveNews.length > 0 ? liveNews : undefined} loading={isLoadingLive} language={language} />
            <div className="bg-[#D4AF37] rounded-2xl p-6 text-white shadow-lg shadow-indigo-200">
              <Globe className="w-8 h-8 mb-4 opacity-80" />
              <h3 className="text-lg font-bold mb-2">{t.globalMarketImpact}</h3>
              <p className="text-[#F5E6A8] text-sm leading-relaxed whitespace-pre-line">{t.globalMarketImpactDesc}</p>
              <button onClick={fetchGlobalAnalysis} className="mt-4 w-full py-2 bg-white/20 hover:bg-white/30 rounded-lg text-sm font-semibold transition-all flex items-center justify-center gap-2">
                <FileText className="w-4 h-4" />{t.readAnalysis}
              </button>
            </div>
          </div>
        </div>
      </main>

      <AnimatePresence>
        {isAnalysisModalOpen && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setIsAnalysisModalOpen(false)} className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40" />
            <motion.div initial={{ opacity: 0, scale: 0.95, y: 20 }} animate={{ opacity: 1, scale: 1, y: 0 }} exit={{ opacity: 0, scale: 0.95, y: 20 }} className={`fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full max-w-2xl z-50 p-8 rounded-3xl shadow-2xl overflow-y-auto max-h-[80vh] ${isDarkMode ? 'bg-[#1C2541] border border-[#3A506B]' : 'bg-white border border-slate-100'}`}>
              <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-3"><div className="p-2 bg-[#D4AF37]/20 text-[#D4AF37] rounded-xl"><Globe className="w-5 h-5" /></div><h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{t.globalMarketImpact} {t.analysis}</h2></div>
                <button onClick={() => setIsAnalysisModalOpen(false)} className={`p-2 rounded-full transition-colors ${isDarkMode ? 'hover:bg-[#2A3B5C] text-slate-400' : 'hover:bg-slate-100 text-slate-500'}`}><X className="w-5 h-5" /></button>
              </div>
              {isAnalyzingGlobal ? <div className="flex flex-col items-center justify-center py-20 gap-4"><Loader2 className="w-10 h-10 text-[#D4AF37] animate-spin" /><p className="text-slate-500 font-medium">{t.analyzing}</p></div> : <div className={`prose max-w-none ${isDarkMode ? 'prose-invert' : 'prose-slate'}`}><ReactMarkdown>{globalAnalysis || ''}</ReactMarkdown></div>}
              <button onClick={() => setIsAnalysisModalOpen(false)} className="w-full mt-8 py-4 bg-[#D4AF37] hover:bg-[#C5A017] text-white rounded-2xl font-bold transition-all">{t.closeDetails}</button>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {selectedStock && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setSelectedStock(null)} className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40" />
            <motion.div initial={{ opacity: 0, scale: 0.95, y: 20 }} animate={{ opacity: 1, scale: 1, y: 0 }} exit={{ opacity: 0, scale: 0.95, y: 20 }} className={`fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full max-w-lg z-50 p-8 rounded-3xl shadow-2xl ${isDarkMode ? 'bg-[#1C2541] border border-[#3A506B]' : 'bg-white border border-slate-100'}`}>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 bg-[#D4AF37] rounded-2xl flex items-center justify-center text-white font-bold text-xl">{selectedStock.symbol[0]}</div>
                  <div><h2 className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{selectedStock.name}</h2><p className="text-slate-500 font-medium">{selectedStock.symbol} • EGX</p></div>
                </div>
                <button onClick={() => setSelectedStock(null)} className={`p-2 rounded-full transition-colors ${isDarkMode ? 'hover:bg-[#2A3B5C] text-slate-400' : 'hover:bg-slate-100 text-slate-500'}`}><X className="w-6 h-6" /></button>
              </div>
              <div className="grid grid-cols-2 gap-4 mb-8">
                <div className={`p-4 rounded-2xl ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-50'}`}><p className="text-xs font-bold text-slate-400 uppercase mb-1">{language === 'ar' ? 'السعر الحالي' : 'Current Price'}</p><p className={`text-2xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{selectedStock.price} <span className="text-sm font-normal text-slate-400">{t.egp}</span></p></div>
                <div className={`p-4 rounded-2xl ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-50'}`}><p className="text-xs font-bold text-slate-400 uppercase mb-1">{language === 'ar' ? 'التغير اليومي' : 'Daily Change'}</p><p className={`text-2xl font-bold ${selectedStock.change >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>{selectedStock.change >= 0 ? '+' : ''}{selectedStock.changePercent}%</p></div>
              </div>
              <div className={`p-6 rounded-2xl border mb-8 ${isDarkMode ? 'bg-[#2A3B5C]/50 border-[#4A607B]' : 'bg-[#D4AF37]/10/30 border-[#D4AF37]/20'}`}>
                <h3 className={`font-bold mb-4 flex items-center gap-2 ${isDarkMode ? 'text-white' : 'text-white'}`}><BarChart3 className="w-5 h-5" /> {t.investmentCalculator}</h3>
                <div className="space-y-4">
                  <div><label className="text-xs font-bold text-slate-400 uppercase tracking-wider">{t.investmentAmount}</label><input type="number" value={investmentAmount} onChange={(e) => setInvestmentAmount(Number(e.target.value))} className={`w-full mt-1 p-3 border-none rounded-xl focus:ring-2 focus:ring-[#D4AF37] outline-none font-bold ${isDarkMode ? 'bg-[#2A3B5C] text-white' : 'bg-white text-slate-900 shadow-sm'}`} /></div>
                  <div className="flex items-center justify-between p-4 bg-[#D4AF37] rounded-xl text-white"><div><p className="text-[10px] font-bold uppercase opacity-80">{t.estimatedShares}</p><p className="text-2xl font-bold">{shareCount.toLocaleString()}</p></div><div className="text-right"><p className="text-[10px] font-bold uppercase opacity-80">{t.totalCost}</p><p className="text-lg font-bold">≈ {investmentAmount.toLocaleString()} {t.egp}</p></div></div>
                </div>
              </div>
              <div className="space-y-4">
                <h3 className={`font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{t.stockAnalysis}</h3>
                <p className="text-sm text-slate-500 leading-relaxed">{selectedStock.name} ({selectedStock.symbol}) {language === 'ar' ? 'يظهر حالياً' : 'is currently showing'} {selectedStock.change >= 0 ? t.bullish : t.bearish} {t.stockMomentum}. {t.volatility} {t.investorsWatching}</p>
              </div>
              <button onClick={() => setSelectedStock(null)} className="w-full mt-8 py-4 bg-[#D4AF37] hover:bg-[#C5A017] text-white rounded-2xl font-bold shadow-lg shadow-indigo-200 transition-all">{t.closeDetails}</button>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      <footer className={`border-t py-8 mt-12 transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-200'}`}>
        <div className="max-w-7xl mx-auto px-4 text-center"><p className="text-slate-400 text-sm">{t.footerText}</p></div>
      </footer>

      <AnimatePresence>
        {isSettingsOpen && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setIsSettingsOpen(false)} className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40" />
            <motion.div initial={{ opacity: 0, scale: 0.95, y: 20 }} animate={{ opacity: 1, scale: 1, y: 0 }} exit={{ opacity: 0, scale: 0.95, y: 20 }} className={`fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full max-w-md z-50 p-6 rounded-3xl shadow-2xl ${isDarkMode ? 'bg-[#1C2541] border border-[#3A506B]' : 'bg-white border border-slate-100'}`}>
              <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-3"><div className="p-2 bg-[#D4AF37]/20 text-[#D4AF37] rounded-xl"><Settings className="w-5 h-5" /></div><h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>{t.settings}</h2></div>
                <button onClick={() => setIsSettingsOpen(false)} className={`p-2 rounded-full transition-colors ${isDarkMode ? 'hover:bg-[#2A3B5C] text-slate-400' : 'hover:bg-slate-100 text-slate-500'}`}><X className="w-5 h-5" /></button>
              </div>
              <div className="space-y-8">
                <div className="space-y-3">
                  <label className="text-xs font-bold text-slate-400 uppercase tracking-widest">{t.language}</label>
                  <div className={`flex p-1 rounded-2xl ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-100'}`}>
                    <button onClick={() => setLanguage('en')} className={`flex-1 flex items-center justify-center gap-2 py-3 rounded-xl text-sm font-bold transition-all ${language === 'en' ? 'bg-white text-[#D4AF37] shadow-sm' : 'text-slate-400 hover:text-slate-200'}`}>{t.english}</button>
                    <button onClick={() => setLanguage('ar')} className={`flex-1 flex items-center justify-center gap-2 py-3 rounded-xl text-sm font-bold transition-all ${language === 'ar' ? 'bg-white text-[#D4AF37] shadow-sm' : 'text-slate-400 hover:text-slate-600'}`}>{t.arabic}</button>
                  </div>
                </div>
                <div className="space-y-3">
                  <label className="text-xs font-bold text-slate-400 uppercase tracking-widest">{t.appearance}</label>
                  <div className={`flex p-1 rounded-2xl ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-100'}`}>
                    <button onClick={() => setIsDarkMode(false)} className={`flex-1 flex items-center justify-center gap-2 py-3 rounded-xl text-sm font-bold transition-all ${!isDarkMode ? 'bg-white text-[#D4AF37] shadow-sm' : 'text-slate-400 hover:text-slate-200'}`}><Sun className="w-4 h-4" /> {t.light}</button>
                    <button onClick={() => setIsDarkMode(true)} className={`flex-1 flex items-center justify-center gap-2 py-3 rounded-xl text-sm font-bold transition-all ${isDarkMode ? 'bg-[#1C2541] text-[#D4AF37] shadow-sm' : 'text-slate-400 hover:text-slate-600'}`}><Moon className="w-4 h-4" /> {t.dark}</button>
                  </div>
                </div>
                <div className="space-y-3">
                  <label className="text-xs font-bold text-slate-400 uppercase tracking-widest">{t.defaultView}</label>
                  <div className="grid grid-cols-1 gap-2">
                    {[{ id: 'overview', label: t.overview, icon: BarChart3 }, { id: 'stocks', label: t.stocks, icon: TrendingUp }, { id: 'currencies', label: t.currencies, icon: DollarSign }, { id: 'metals', label: t.metals, icon: Coins }].map((item) => (
                      <button key={item.id} onClick={() => setDefaultCategory(item.id)} className={`flex items-center justify-between p-4 rounded-2xl border transition-all ${defaultCategory === item.id ? 'border-[#D4AF37] bg-[#D4AF37]/10/50 text-[#D4AF37] ring-1 ring-[#D4AF37]' : `${isDarkMode ? 'border-[#3A506B] hover:border-[#4A607B] text-slate-300' : 'border-slate-100 hover:border-[#D4AF37]/20 text-slate-600'}`}`}>
                        <div className="flex items-center gap-3"><item.icon className="w-5 h-5 opacity-70" /><span className="font-semibold">{item.label}</span></div>
                        {defaultCategory === item.id && <Check className="w-4 h-4" />}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              <button onClick={() => setIsSettingsOpen(false)} className="w-full mt-8 py-4 bg-[#D4AF37] hover:bg-[#C5A017] text-white rounded-2xl font-bold shadow-lg shadow-indigo-200 transition-all">{t.savePreferences}</button>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
}