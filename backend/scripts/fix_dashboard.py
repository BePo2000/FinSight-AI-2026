import sys
import re

filepath = r'c:\Users\Administrator\Desktop\FinSight_Project\finsight-frontend\src\components\Dashboard.tsx'
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def replace_lines(start_idx, end_idx, new_lines_str):
    global lines
    new_lines = [l + '\n' for l in new_lines_str.split('\n')]
    lines = lines[:start_idx] + new_lines + lines[end_idx:]

# 1. Ticker items
start_1 = -1
end_1 = -1
for i, line in enumerate(lines):
    if 'const tickerItems = useMemo(() => [' in line:
        start_1 = i - 1
        break
for i in range(start_1, len(lines)):
    if '  ], [liveStats, language]);' in lines[i]:
        end_1 = i + 1
        break

new_ticker = """  const getCurrChange = (code: string) => liveStats?.currencyChanges?.[code] ?? 0;
  const getGoldChange = (key: string) => liveStats?.goldChanges?.[key] ?? 0;

  // Ticker items — memoised, using REAL change % from API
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
  ], [liveStats, language]);"""
if start_1 != -1 and end_1 != -1:
    replace_lines(start_1, end_1, new_ticker)

# 2. Data parsing
start_2 = -1
end_2 = -1
for i, line in enumerate(lines):
    if '      let egpRate = 48.50;' in line:
        start_2 = i
        break
for i in range(start_2, len(lines)):
    if '      const structuredData = {' in lines[i]:
        for j in range(i, len(lines)):
            if '      };' in lines[j]:
                end_2 = j + 1
                break
        break

new_parsing = """      let egpRate = 48.50;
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
      };"""
if start_2 != -1 and end_2 != -1:
    replace_lines(start_2, end_2, new_parsing)

# 3. Stats
start_3 = -1
end_3 = -1
for i, line in enumerate(lines):
    if '  const stats = [' in line:
        start_3 = i
        break
for i in range(start_3, len(lines)):
    if '  ];' in lines[i]:
        end_3 = i + 1
        break

new_stats = """  const goldChangeVal = liveStats?.goldChanges?.['21k'] ?? 0;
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
  ];"""
if start_3 != -1 and end_3 != -1:
    replace_lines(start_3, end_3, new_stats)

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)
