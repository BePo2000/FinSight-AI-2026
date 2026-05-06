'use client';

import React, { useMemo } from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export interface TickerItem {
  label: string;
  value: string | number;
  change?: number;
  unit?: string;
}

interface PriceTickerProps {
  items: TickerItem[];
  isDarkMode?: boolean;
}

const TickerCell: React.FC<{ item: TickerItem }> = React.memo(({ item }) => {
  const [flash, setFlash] = React.useState<'up' | 'down' | null>(null);
  const prevValue = React.useRef(item.value);

  React.useEffect(() => {
    if (prevValue.current !== item.value) {
      setFlash(item.value > prevValue.current ? 'up' : 'down');
      prevValue.current = item.value;
      const t = setTimeout(() => setFlash(null), 1000);
      return () => clearTimeout(t);
    }
  }, [item.value]);

  const changeEl = useMemo(() => {
    if (item.change === undefined) return null;
    const isUp = item.change > 0;
    const isFlat = item.change === 0;
    const color = isFlat ? 'text-slate-400' : isUp ? 'text-emerald-400' : 'text-rose-400';
    const Icon = isFlat ? Minus : isUp ? TrendingUp : TrendingDown;
    return (
      <span className={`flex items-center gap-0.5 text-[10px] font-bold ${color}`}>
        <Icon className="w-2.5 h-2.5 flex-shrink-0" />
        {!isFlat && (isUp ? '+' : '')}{item.change.toFixed(2)}%
      </span>
    );
  }, [item.change]);

  return (
    <div className={`flex items-center gap-2.5 px-5 py-2 border-r border-white/5 flex-shrink-0 select-none transition-colors duration-500 ${flash === 'up' ? 'bg-emerald-500/20' : flash === 'down' ? 'bg-rose-500/20' : ''}`}>
      <span className="text-slate-500 text-[10px] font-bold uppercase tracking-widest whitespace-nowrap">
        {item.label}
      </span>
      <span className="text-white text-xs font-bold tabular-nums whitespace-nowrap">
        {typeof item.value === 'number' ? item.value.toLocaleString() : item.value}
        {item.unit && (
          <span className="text-slate-500 text-[10px] ml-1 font-normal">{item.unit}</span>
        )}
      </span>
      {changeEl}
    </div>
  );
});
TickerCell.displayName = 'TickerCell';

// Separator between duplicated sets
const Separator: React.FC = () => (
  <div className="flex items-center px-4 flex-shrink-0">
    <span className="w-1 h-1 rounded-full bg-[#D4AF37]/40" />
  </div>
);

export const PriceTicker: React.FC<PriceTickerProps> = React.memo(({ items, isDarkMode }) => {
  // Triplicate items for seamless infinite loop
  const tripled = useMemo(() => [...items, ...items, ...items], [items]);

  if (!items || items.length === 0) return null;

  return (
    <div
      className="overflow-hidden relative"
      style={{
        background: isDarkMode ? '#060D1F' : '#0B132B',
        borderBottom: '1px solid rgba(58,80,107,0.6)',
        height: '34px',
      }}
    >
      {/* Left fade gradient */}
      <div
        className="absolute left-0 top-0 bottom-0 w-12 z-10 pointer-events-none"
        style={{ background: `linear-gradient(to right, ${isDarkMode ? '#060D1F' : '#0B132B'}, transparent)` }}
      />
      {/* Right fade gradient */}
      <div
        className="absolute right-0 top-0 bottom-0 w-12 z-10 pointer-events-none"
        style={{ background: `linear-gradient(to left, ${isDarkMode ? '#060D1F' : '#0B132B'}, transparent)` }}
      />

      {/* Scrolling track — inline style bypasses Tailwind CSS purge */}
      <div
        className="flex items-center h-full"
        style={{
          width: 'max-content',
          animation: 'ticker-scroll 40s linear infinite',
          willChange: 'transform',
        }}
      >
        {tripled.map((item, i) => (
          <React.Fragment key={`${item.label}-${i}`}>
            <TickerCell item={item} />
            {/* Dot separator after every original set */}
            {(i + 1) % items.length === 0 && i < tripled.length - 1 && <Separator />}
          </React.Fragment>
        ))}
      </div>
    </div>
  );
});

PriceTicker.displayName = 'PriceTicker';
