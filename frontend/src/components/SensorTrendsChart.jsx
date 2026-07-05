import { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { sensorTrendsData } from '../data/mockData';
import { useTheme } from '../context/ThemeContext';

const sensors = [
  { key: 'rpm',         label: 'Core Speed (Nc)',  color: '#2563eb' },
  { key: 'temperature', label: 'Combustor Temp (T30)', color: '#d97706' },
  { key: 'pressure',    label: 'Compressor Pressure (P30)', color: '#059669' },
  { key: 'vibration',   label: 'Vibration',  color: '#dc2626' },
];

const Tip = ({ active, payload, label }) =>
  active && payload?.length ? (
    <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '6px 10px', fontSize: '11px', boxShadow: '0 2px 8px rgba(0,0,0,0.12)' }}>
      <p style={{ margin: '0 0 4px', color: 'var(--t-text-3)' }}>{label}</p>
      {payload.map(p => (
        <p key={p.dataKey} style={{ margin: 0, color: p.color, fontWeight: 700 }}>{p.name}: {p.value}</p>
      ))}
    </div>
  ) : null;

export default function SensorTrendsChart({ fullHeight, data }) {
  const [active, setActive] = useState(['rpm', 'temperature']);
  const { isDark } = useTheme();
  const tick = isDark ? '#4b5563' : '#9ca3af';
  const grid = isDark ? '#1f2937' : '#e5e7eb';

  const toggle = key => setActive(prev => prev.includes(key) ? prev.filter(k => k !== key) : [...prev, key]);

  const chartData = data && data.length > 0 ? data : sensorTrendsData;

  return (
    <div style={{ padding: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
        <span style={{ fontSize: '12px', fontWeight: 700, color: 'var(--t-text-2)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Sensor Trends</span>
        <div style={{ display: 'flex', gap: '0.4rem' }}>
          {sensors.map(({ key, label, color }) => (
            <button key={key} onClick={() => toggle(key)} style={{
              fontSize: '10px', fontWeight: 600, padding: '2px 8px', borderRadius: '4px', cursor: 'pointer', transition: 'all 0.12s',
              border: `1.5px solid ${active.includes(key) ? color : 'var(--t-border)'}`,
              background: active.includes(key) ? `${color}18` : 'var(--t-bg-card)',
              color: active.includes(key) ? color : 'var(--t-text-4)',
            }}>
              {label}
            </button>
          ))}
        </div>
      </div>

      <ResponsiveContainer width="100%" height={fullHeight ? 260 : 180}>
        <LineChart data={chartData} margin={{ top: 2, right: 4, left: -24, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke={grid} vertical={false} />
          <XAxis dataKey="time" tick={{ fill: tick, fontSize: 10 }} axisLine={false} tickLine={false} interval={3} />
          <YAxis tick={{ fill: tick, fontSize: 10 }} axisLine={false} tickLine={false} />
          <Tooltip content={<Tip />} />
          {sensors.filter(({ key }) => active.includes(key)).map(({ key, label, color }) => (
            <Line key={key} type="monotone" dataKey={key} name={label} stroke={color}
              strokeWidth={2} dot={false} activeDot={{ r: 4, stroke: isDark ? '#111827' : '#fff', strokeWidth: 2 }} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
