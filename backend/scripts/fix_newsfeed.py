import sys

filepath = r'c:\Users\Administrator\Desktop\FinSight_Project\finsight-frontend\src\components\NewsFeed.tsx'
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def replace_lines(start_idx, end_idx, new_lines_str):
    global lines
    new_lines = [l + '\n' for l in new_lines_str.split('\n')]
    lines = lines[:start_idx] + new_lines + lines[end_idx:]

# 1. Update NewsItem interface
start_1, end_1 = -1, -1
for i, line in enumerate(lines):
    if 'interface NewsItem {' in line:
        start_1 = i
        break
for i in range(start_1, len(lines)):
    if '}' in lines[i]:
        end_1 = i + 1
        break

new_interface = """interface NewsItem {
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
}"""
if start_1 != -1 and end_1 != -1:
    replace_lines(start_1, end_1, new_interface)

# 2. Add filters and badges to component
start_2, end_2 = -1, -1
for i, line in enumerate(lines):
    if '  const [expanded, setExpanded] = useState(false);' in line:
        start_2 = i
        break
for i in range(start_2, len(lines)):
    if '  return (' in lines[i]:
        end_2 = i
        break

new_logic = """  const [expanded, setExpanded] = useState(false);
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
"""
if start_2 != -1 and end_2 != -1:
    replace_lines(start_2, end_2, new_logic)

# 3. Update the header to include category filters
start_3, end_3 = -1, -1
for i, line in enumerate(lines):
    if '      {/* Header */}' in line:
        start_3 = i
        break
for i in range(start_3, len(lines)):
    if '      {/* News List */}' in lines[i]:
        end_3 = i
        break

new_header = """      {/* Header & Filters */}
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

"""
if start_3 != -1 and end_3 != -1:
    replace_lines(start_3, end_3, new_header)

# 4. Update the news item rendering
start_4, end_4 = -1, -1
for i, line in enumerate(lines):
    if '                  className={`group flex items-start gap-4 p-5 transition-colors ${isDarkMode ? \\\'hover:bg-[#2A3B5C]\\\' : \\\'hover:bg-slate-50\\\'}`}' in line:
        start_4 = i + 1
        break
    # Or without backslash escaping if we read raw:
    elif 'className={`group flex items-start gap-4 p-5 transition-colors ${isDarkMode ? \'hover:bg-[#2A3B5C]\' : \'hover:bg-slate-50\'}`}' in line:
        start_4 = i + 1
        break
for i in range(start_4, len(lines)):
    if '                </motion.a>' in lines[i]:
        end_4 = i
        break

new_item = """                  {/* Index or Image */}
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
"""
if start_4 != -1 and end_4 != -1:
    replace_lines(start_4, end_4, new_item)

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)
