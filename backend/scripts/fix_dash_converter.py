import sys

filepath = r'c:\Users\Administrator\Desktop\FinSight_Project\finsight-frontend\src\components\Dashboard.tsx'
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def replace_lines(start_idx, end_idx, new_lines_str):
    global lines
    new_lines = [l + '\n' for l in new_lines_str.split('\n')]
    lines = lines[:start_idx] + new_lines + lines[end_idx:]

# 1. Add import
for i, line in enumerate(lines):
    if 'import { NewsFeed } from' in line:
        lines.insert(i + 1, 'import { CurrencyConverter } from \'./CurrencyConverter\';\n')
        break

# 2. Find currencies tab content
start_idx = -1
end_idx = -1
for i, line in enumerate(lines):
    if '          {currentView === \'currencies\' && (' in line:
        start_idx = i + 1
        break
for i in range(start_idx, len(lines)):
    if '          )}' in lines[i]:
        end_idx = i
        break

new_currencies_tab = """            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 animate-fade-slide-up">
              <div className="lg:col-span-2 rounded-2xl shadow-sm border p-6" style={{ background: isDarkMode ? '#1C2541' : '#ffffff', borderColor: isDarkMode ? '#3A506B' : '#f1f5f9' }}>
                <MarketChart 
                  data={usdHistory} 
                  title={language === 'ar' ? "الدولار الأمريكي / الجنيه المصري" : "USD/EGP Exchange Rate"}
                  color="#10b981" 
                  isDarkMode={isDarkMode}
                  onRangeChange={setChartRange}
                  currentRange={chartRange}
                  language={language}
                />
                
                <div className="mt-8">
                  <h3 className={`text-sm font-bold mb-4 uppercase tracking-wider ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                    {language === 'ar' ? 'أسعار الصرف الأخرى' : 'Other Exchange Rates'}
                  </h3>
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                    {liveStats?.otherCurrencies?.map((curr: any) => (
                      <div key={curr.code} className={`p-4 rounded-xl border transition-colors ${isDarkMode ? 'bg-[#0B132B] border-[#3A506B] hover:bg-[#2A3B5C]' : 'bg-slate-50 border-slate-100 hover:bg-slate-100'}`}>
                        <div className="flex justify-between items-start mb-2">
                          <span className="font-bold text-sm text-[#D4AF37]">{curr.code}</span>
                          <span className={`text-[10px] font-bold ${curr.change >= 0 ? 'text-emerald-500' : 'text-rose-500'}`}>
                            {curr.change > 0 ? '+' : ''}{curr.change?.toFixed(2)}%
                          </span>
                        </div>
                        <div className={`text-xs mb-1 line-clamp-1 ${isDarkMode ? 'text-slate-400' : 'text-slate-500'}`}>{curr.name}</div>
                        <div className={`text-lg font-bold tabular-nums ${isDarkMode ? 'text-white' : 'text-slate-800'}`}>
                          {curr.rate?.toFixed(2)} <span className="text-[10px] text-slate-500">EGP</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
              
              <div className="lg:col-span-1 space-y-6">
                <CurrencyConverter 
                  currencies={liveStats?.otherCurrencies || []} 
                  egpRate={liveStats?.egpRate || 48.50}
                  isDarkMode={isDarkMode}
                  language={language}
                />
              </div>
            </div>"""
if start_idx != -1 and end_idx != -1:
    replace_lines(start_idx, end_idx, new_currencies_tab)

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)
