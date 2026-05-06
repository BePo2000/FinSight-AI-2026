'use client';

import React, { useState } from 'react';
import { Newspaper, ExternalLink, ChevronDown, ChevronUp } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';

const INITIAL_VISIBLE = 6;

const FALLBACK_NEWS: NewsItem[] = [
  { id: 1, title: 'EGX30 hits record high as foreign investment flows increase', time: '2h ago', source: 'Enterprise', url: 'https://enterprise.press' },
  { id: 2, title: 'Central Bank of Egypt maintains interest rates in latest meeting', time: '5h ago', source: 'Ahram Online', url: 'https://english.ahram.org.eg' },
  { id: 3, title: 'Gold prices stabilize in Cairo markets after global fluctuations', time: '8h ago', source: 'Egypt Today', url: 'https://www.egypttoday.com' },
  { id: 4, title: 'New Suez Canal economic zone projects announced', time: '1d ago', source: 'Daily News Egypt', url: 'https://www.dailynewsegypt.com' },
  { id: 5, title: 'Egyptian Pound strengthens against dollar in interbank trading', time: '1d ago', source: 'Reuters', url: 'https://reuters.com' },
  { id: 6, title: 'CIB reports record profits in Q1 2026 amid economic stability', time: '2d ago', source: 'Mubasher', url: 'https://mubasher.info' },
  { id: 7, title: 'IMF revises Egypt growth forecast upward to 4.8% for 2026', time: '2d ago', source: 'Bloomberg', url: 'https://bloomberg.com' },
];

interface NewsItem {
  id: number | string;
  title: string;
  time?: string;
  source?: string;
  url?: string;
  published_at?: string;
  summary?: string;
  image_url?: string;
  category?: string;
  sentiment?: string;
  sentiment_score?: number;
}

interface NewsFeedProps {
  isDarkMode?: boolean;
  news?: NewsItem[];
  loading?: boolean;
  language?: 'en' | 'ar';
}

function formatTime(item: NewsItem): string {
  if (item.published_at) {
    const d = new Date(item.published_at);
    const now = new Date();
    const diffMs = now.getTime() - d.getTime();
    const diffH = Math.floor(diffMs / 3600000);
    if (diffH < 1) return '< 1h ago';
    if (diffH < 24) return `${diffH}h ago`;
    return `${Math.floor(diffH / 24)}d ago`;
  }
  return item.time || '';
}

export const NewsFeed: React.FC<NewsFeedProps> = ({ isDarkMode, news, loading = false, language = 'en' }) => {
  const [expanded, setExpanded] = useState(false);
  const [activeCategory, setActiveCategory] = useState<string>('All');
  
  const allNews = (news && news.length > 0) ? news : FALLBACK_NEWS;
  
  const filteredNews = activeCategory === 'All' 
    ? allNews 
    : allNews.filter(n => n.category === activeCategory);
    
  const visibleNews = expanded ? filteredNews : filteredNews.slice(0, INITIAL_VISIBLE);
  const hasMore = filteredNews.length > INITIAL_VISIBLE;

  const showMoreLabel = language === 'ar' ? 'عرض المزيد' : 'Show More';
  const showLessLabel = language === 'ar' ? 'عرض أقل' : 'Show Less';
  const newsLabel = language === 'ar' ? 'أخبار السوق' : 'Market News';
  
  const categories = ['All', ...Array.from(new Set(allNews.map(n => n.category).filter(Boolean)))];

  const getSentimentColor = (sentiment?: string) => {
    if (sentiment === 'positive') return isDarkMode ? 'text-emerald-400 bg-emerald-400/10' : 'text-emerald-700 bg-emerald-50';
    if (sentiment === 'negative') return isDarkMode ? 'text-rose-400 bg-rose-400/10' : 'text-rose-700 bg-rose-50';
    return isDarkMode ? 'text-slate-400 bg-slate-400/10' : 'text-slate-500 bg-slate-100';
  };

  return (
    <div className={`rounded-2xl shadow-sm border transition-colors ${isDarkMode ? 'bg-[#1C2541] border-[#3A506B]' : 'bg-white border-slate-100'}`}>
      {/* Header & Filters */}
      <div className={`p-5 border-b flex flex-col gap-4 ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-50'}`}>
        <div className="flex items-center gap-2">
          <div className={`p-2 rounded-lg ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-50'}`}>
            <Newspaper className={`w-5 h-5 ${isDarkMode ? 'text-[#D4AF37]' : 'text-slate-600'}`} />
          </div>
          <h2 className={`text-xl font-bold ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>{newsLabel}</h2>
          <span className={`ml-auto text-xs font-medium px-2 py-1 rounded-full ${isDarkMode ? 'bg-[#2A3B5C] text-slate-400' : 'bg-slate-100 text-slate-500'}`}>
            {filteredNews.length}
          </span>
        </div>
        
        {categories.length > 1 && (
          <div className="flex gap-2 overflow-x-auto pb-1 scrollbar-hide">
            {categories.map(cat => (
              <button
                key={cat}
                onClick={() => setActiveCategory(cat || 'All')}
                className={`whitespace-nowrap px-3 py-1 rounded-full text-xs font-semibold transition-colors ${
                  activeCategory === cat
                    ? 'bg-[#D4AF37] text-white'
                    : isDarkMode
                      ? 'bg-[#2A3B5C] text-slate-300 hover:bg-[#3A506B]'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                {cat === 'All' ? (language === 'ar' ? 'الكل' : 'All') : cat}
              </button>
            ))}
          </div>
        )}
      </div>


      {/* News List */}
      <div className={`divide-y ${isDarkMode ? 'divide-[#3A506B]' : 'divide-slate-50'}`}>
        {loading ? (
          Array(4).fill(0).map((_, i) => (
            <div key={i} className="p-5 animate-pulse space-y-2">
              <div className={`h-4 rounded w-full ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-100'}`}></div>
              <div className={`h-3 rounded w-1/4 ${isDarkMode ? 'bg-[#2A3B5C]' : 'bg-slate-100'}`}></div>
            </div>
          ))
        ) : (
          <>
            <AnimatePresence initial={false}>
              {visibleNews.map((item, idx) => (
                <motion.a
                  key={item.id}
                  href={item.url || '#'}
                  target="_blank"
                  rel="noopener noreferrer"
                  initial={{ opacity: 0, y: -8 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  transition={{ duration: 0.2, delay: idx * 0.03 }}
                  className={`group flex items-start gap-4 p-5 transition-colors ${isDarkMode ? 'hover:bg-[#2A3B5C]' : 'hover:bg-slate-50'}`}
                >
                  {/* Index or Image */}
                  {item.image_url ? (
                    <img src={item.image_url} alt="" className="w-12 h-12 object-cover rounded-lg flex-shrink-0" />
                  ) : (
                    <span className={`flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold ${isDarkMode ? 'bg-[#2A3B5C] text-slate-400' : 'bg-slate-100 text-slate-500'}`}>
                      {idx + 1}
                    </span>
                  )}
                  
                  <div className="flex-1 min-w-0">
                    <h3 className={`text-sm font-semibold group-hover:text-[#D4AF37] transition-colors leading-snug line-clamp-2 ${isDarkMode ? 'text-slate-200' : 'text-slate-800'}`}>
                      {item.title}
                    </h3>
                    
                    {item.summary && (
                      <p className={`text-xs mt-1 line-clamp-2 ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                        {item.summary}
                      </p>
                    )}
                    
                    <div className="flex items-center flex-wrap gap-2 mt-2">
                      {item.source && (
                        <span className={`text-[10px] font-bold tracking-wider px-1.5 py-0.5 rounded ${isDarkMode ? 'text-slate-300 bg-[#0B132B]' : 'text-slate-600 bg-slate-200'}`}>
                          {item.source}
                        </span>
                      )}
                      {item.sentiment && item.sentiment !== 'neutral' && (
                        <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded capitalize ${getSentimentColor(item.sentiment)}`}>
                          {item.sentiment === 'positive' ? (language === 'ar' ? 'إيجابي' : 'Positive') : (language === 'ar' ? 'سلبي' : 'Negative')}
                        </span>
                      )}
                      <span className="text-[10px] text-slate-400 font-medium">{formatTime(item)}</span>
                    </div>
                  </div>
                  <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-[#D4AF37] flex-shrink-0 mt-1 transition-colors" />

                </motion.a>
              ))}
            </AnimatePresence>
          </>
        )}
      </div>

      {/* Show More / Less Toggle */}
      {!loading && hasMore && (
        <div className={`p-4 border-t ${isDarkMode ? 'border-[#3A506B]' : 'border-slate-50'}`}>
          <button
            onClick={() => setExpanded(prev => !prev)}
            className={`w-full py-2.5 flex items-center justify-center gap-2 rounded-xl text-sm font-semibold transition-all ${
              isDarkMode
                ? 'text-[#D4AF37] hover:bg-[#2A3B5C] border border-[#3A506B]'
                : 'text-[#D4AF37] hover:bg-[#D4AF37]/5 border border-[#D4AF37]/30'
            }`}
          >
            {expanded ? (
              <><ChevronUp className="w-4 h-4" />{showLessLabel}</>
            ) : (
              <><ChevronDown className="w-4 h-4" />{showMoreLabel} ({allNews.length - INITIAL_VISIBLE})</>
            )}
          </button>
        </div>
      )}
    </div>
  );
};
