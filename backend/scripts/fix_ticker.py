import sys

filepath = r'c:\Users\Administrator\Desktop\FinSight_Project\finsight-frontend\src\components\PriceTicker.tsx'
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

def replace_lines(start_idx, end_idx, new_lines_str):
    global lines
    new_lines = [l + '\n' for l in new_lines_str.split('\n')]
    lines = lines[:start_idx] + new_lines + lines[end_idx:]

start_1, end_1 = -1, -1
for i, line in enumerate(lines):
    if 'const TickerCell: React.FC<{ item: TickerItem }> = React.memo(({ item }) => {' in line:
        start_1 = i
        break
for i in range(start_1, len(lines)):
    if 'TickerCell.displayName = \'TickerCell\';' in lines[i]:
        end_1 = i
        break

new_cell = """const TickerCell: React.FC<{ item: TickerItem }> = React.memo(({ item }) => {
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
});"""
if start_1 != -1 and end_1 != -1:
    replace_lines(start_1, end_1, new_cell)

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)
