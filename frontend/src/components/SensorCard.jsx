import { Thermometer, Gauge, Fuel, Droplets, Activity, Flame } from 'lucide-react';

const iconMap = { Thermometer, Gauge, Fuel, Droplets, Activity, Flame };

const statusMap = {
  green:  { dot: '#059669', label: 'Normal',   text: '#059669', bg: '#d1fae5', border: '#6ee7b7' },
  yellow: { dot: '#d97706', label: 'Warning',  text: '#d97706', bg: '#fef3c7', border: '#fde68a' },
  red:    { dot: '#dc2626', label: 'Critical', text: '#dc2626', bg: '#fee2e2', border: '#fca5a5' },
};

export default function SensorCard({ label: name, value, icon, trend, status, large }) {
  const Icon = iconMap[icon];
  const isUp = trend.startsWith('+');
  const sm   = statusMap[status] ?? statusMap.green;

  return (
    <div style={{
      background: 'var(--t-bg-card)',
      border: '1px solid var(--t-border)',
      borderLeft: `3px solid ${sm.dot}`,
      borderRadius: '6px',
      padding: large ? '1rem 1.1rem' : '0.75rem 0.9rem',
      display: 'flex', flexDirection: 'column', gap: '0.5rem',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          {Icon && <Icon size={large ? 15 : 12} color="var(--t-text-3)" />}
          <span style={{ fontSize: large ? '13px' : '11px', fontWeight: 600, color: 'var(--t-text-2)' }}>{name}</span>
        </div>
        <span style={{
          fontSize: '10px', fontWeight: 700, padding: '2px 8px', borderRadius: '4px',
          color: sm.text, background: sm.bg, border: `1px solid ${sm.border}`,
        }}>{sm.label}</span>
      </div>

      <span style={{ fontSize: large ? '1.6rem' : '1.2rem', fontWeight: 800, color: 'var(--t-text-1)', lineHeight: 1 }}>{value}</span>

      <span style={{ fontSize: large ? '11px' : '10px', fontWeight: 600, color: isUp ? '#d97706' : '#059669' }}>
        {trend} from last reading
      </span>
    </div>
  );
}
