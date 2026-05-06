'use client';

import React from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';
import {
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts';

interface ChartProps {
  data: any[];
  color?: string;
  dataKey?: string;
  title?: string;
  showPattern?: boolean;
  isDarkMode?: boolean;
  onRangeChange?: (range: string) => void;
  currentRange?: string;
  loading?: boolean;
  language?: 'en' | 'ar';
}

const RANGES = ['1D', '1W', '1M', 'All'] as const;

const RANGE_LABELS: Record<string, { en: string; ar: string }> = {
  '1D': { en: '1 Day', ar: 'يوم' },
  '1W': { en: '1 Week', ar: 'أسبوع' },
  '1M': { en: '1 Month', ar: 'شهر' },
  'All': { en: 'All', ar: 'الكل' },
};

export const MarketChart: React.FC<ChartProps> = React.memo(({
  data,
  color = '#2563eb',
  dataKey = 'price',
  title,
  showPattern = false,
  isDarkMode = false,
  onRangeChange,
  currentRange = '1M',
  loading = false,
  language = 'en',
}) => {
  const chartId = React.useId().replace(/:/g, '');
  const [mounted, setMounted] = React.useState(false);

  React.useEffect(() => {
    setMounted(true);
  }, []);

  const filteredData = React.useMemo(() => {
    if (!data || data.length === 0) return [];
    switch (currentRange) {
      case '1D': return data.slice(-2);
      case '1W': return data.slice(-7);
      case '1M': return data.slice(-30);
      case 'All': return data;
      default: return data;
    }
  }, [data, currentRange]);

  // Compute current value and trend from filtered data
  const { currentValue, trendPercent, isUp } = React.useMemo(() => {
    if (!filteredData || filteredData.length < 2) {
      return { currentValue: filteredData?.[0]?.[dataKey], trendPercent: 0, isUp: true };
    }
    const first = filteredData[0]?.[dataKey] ?? 0;
    const last = filteredData[filteredData.length - 1]?.[dataKey] ?? 0;
    const pct = first !== 0 ? ((last - first) / first) * 100 : 0;
    return { currentValue: last, trendPercent: Math.abs(pct), isUp: last >= first };
  }, [filteredData, dataKey]);

  return (
    <div className="w-full relative overflow-hidden">
      {/* Header row: title + range buttons */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
        <div className="flex items-start gap-3">
          {title && (
            <div>
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">{title}</p>
              {currentValue !== undefined && (
                <div className="flex items-center gap-2 mt-0.5">
                  <span className={`text-xl font-bold tabular-nums ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
                    {typeof currentValue === 'number' ? currentValue.toLocaleString(undefined, { maximumFractionDigits: 2 }) : currentValue}
                  </span>
                  <span
                    className={`flex items-center gap-0.5 text-xs font-bold px-2 py-0.5 rounded-full ${
                      isUp
                        ? 'text-emerald-700 bg-emerald-50'
                        : 'text-rose-700 bg-rose-50'
                    }`}
                  >
                    {isUp ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                    {isUp ? '+' : '-'}{trendPercent.toFixed(2)}%
                  </span>
                </div>
              )}
            </div>
          )}
        </div>

        <div
          className={`flex flex-wrap p-1 gap-1 rounded-xl self-start sm:self-auto ${
            isDarkMode ? 'bg-[#0B132B]' : 'bg-slate-100'
          }`}
        >
          {RANGES.map((range) => (
            <button
              key={range}
              onClick={() => onRangeChange?.(range)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                currentRange === range
                  ? 'bg-[#D4AF37] text-white shadow-sm shadow-[#D4AF37]/30'
                  : isDarkMode
                  ? 'text-slate-400 hover:text-slate-200 hover:bg-[#2A3B5C]'
                  : 'text-slate-500 hover:text-slate-700 hover:bg-white'
              }`}
            >
              {RANGE_LABELS[range][language]}
            </button>
          ))}
        </div>
      </div>

      {/* Chart wrapper — explicit pixel height prevents Recharts -1 bug */}
      <div style={{ width: '100%', height: '280px', minHeight: '280px', position: 'relative' }}>
        {loading && (
          <div className="absolute inset-0 z-20 flex items-center justify-center rounded-xl"
            style={{ background: isDarkMode ? 'rgba(11,19,43,0.6)' : 'rgba(255,255,255,0.7)', backdropFilter: 'blur(2px)' }}>
            <div className="w-8 h-8 border-4 border-[#D4AF37] border-t-transparent rounded-full animate-spin" />
          </div>
        )}

        {showPattern && (
          <div className="absolute top-0 right-0 z-10 flex items-center gap-1.5 bg-[#D4AF37] text-white text-[10px] font-bold px-2.5 py-1 rounded-full shadow-lg animate-pulse">
            <TrendingUp className="w-3 h-3" />
            {language === 'ar' ? 'نمط مكتشف بالذكاء الاصطناعي' : 'AI PATTERN DETECTED'}
          </div>
        )}

        {mounted && (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={filteredData} margin={{ top: 10, right: 4, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id={`grad-${chartId}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={color} stopOpacity={0.25} />
                <stop offset="95%" stopColor={color} stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
              stroke={isDarkMode ? '#1e2d47' : '#f1f5f9'}
            />
            <XAxis
              dataKey="date"
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 10, fill: '#64748b' }}
              minTickGap={28}
              dy={8}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 10, fill: '#64748b' }}
              domain={['auto', 'auto']}
              width={48}
              tickFormatter={(v) => v >= 1000 ? `${(v / 1000).toFixed(0)}k` : v}
            />
            <Tooltip
              contentStyle={{
                borderRadius: '12px',
                border: 'none',
                boxShadow: '0 20px 40px -8px rgba(0,0,0,0.25)',
                backgroundColor: isDarkMode ? '#1C2541' : '#ffffff',
                color: isDarkMode ? '#f8fafc' : '#0f172a',
                padding: '10px 14px',
              }}
              labelStyle={{ fontSize: 11, fontWeight: 600, marginBottom: 4, color: '#94a3b8' }}
              itemStyle={{ color, fontWeight: 700, fontSize: 13 }}
              cursor={{ stroke: color, strokeWidth: 1, strokeDasharray: '4 4' }}
            />
            <Area
              type="monotone"
              dataKey={dataKey}
              stroke={color}
              strokeWidth={2.5}
              fillOpacity={1}
              fill={`url(#grad-${chartId})`}
              dot={false}
              activeDot={{ r: 5, fill: color, stroke: '#fff', strokeWidth: 2 }}
              animationDuration={600}
              isAnimationActive={true}
            />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
});

MarketChart.displayName = 'MarketChart';
