import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { healthData } from '../data/mockData';
import { useTheme } from '../context/ThemeContext';

const Tip = ({ active, payload, label }) =>
  active && payload?.length ? (
    <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '6px 10px', fontSize: '11px', boxShadow: '0 2px 8px rgba(0,0,0,0.12)' }}>
      <p style={{ margin: 0, color: 'var(--t-text-3)' }}>{label}</p>
      <p style={{ margin: 0, color: '#2563eb', fontWeight: 700 }}>{Number(payload[0].value).toFixed(2)}%</p>
    </div>
  ) : null;

export default function EngineHealthChart({ fullHeight }) {
  const { isDark } = useTheme();
  const tick = isDark ? '#4b5563' : '#9ca3af';
  const grid = isDark ? '#1f2937' : '#e5e7eb';

  return (
    <div style={{ padding: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
        <span style={{ fontSize: '12px', fontWeight: 700, color: 'var(--t-text-2)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Engine Health</span>
        <span style={{ fontSize: '11px', color: '#059669', fontWeight: 700 }}>87.00% avg</span>
      </div>
      <ResponsiveContainer width="100%" height={fullHeight ? 260 : 180}>
        <LineChart data={healthData} margin={{ top: 2, right: 4, left: -24, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke={grid} vertical={false} />
          <XAxis dataKey="time" tick={{ fill: tick, fontSize: 10 }} axisLine={false} tickLine={false} interval={5} />
          <YAxis domain={[70, 100]} tick={{ fill: tick, fontSize: 10 }} axisLine={false} tickLine={false} />
          <Tooltip content={<Tip />} />
          <Line type="monotone" dataKey="health" stroke="#2563eb" strokeWidth={2} dot={false}
            activeDot={{ r: 4, fill: '#2563eb', stroke: isDark ? '#111827' : '#fff', strokeWidth: 2 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
