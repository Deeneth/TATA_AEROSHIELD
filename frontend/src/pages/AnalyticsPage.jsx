import EngineHealthChart  from '../components/EngineHealthChart';
import SensorTrendsChart  from '../components/SensorTrendsChart';

const metrics = [
  { label: 'Avg Health (30 min)', value: '87.00%',       accent: '#059669' },
  { label: 'Peak RPM (30 min)',   value: '8,640',     accent: '#2563eb' },
  { label: 'Max Temp (30 min)',   value: '712°C',     accent: '#d97706' },
  { label: 'Vibration Peak',      value: '2.04 mm/s', accent: '#dc2626' },
];

const insights = [
  { title: 'Degradation Rate',   value: '0.3% / hr', note: 'Slightly above baseline',  accent: '#d97706' },
  { title: 'Thermal Efficiency', value: '91.4%',     note: 'Within specification',      accent: '#059669' },
  { title: 'Anomaly Score',      value: '0.12',      note: 'Low — no anomaly detected', accent: '#2563eb' },
];

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
          <span style={{ background: '#2563eb', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>ANALYTICS</span>
          <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>Historical Trends & Performance</span>
        </div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)' }}>ANALYTICS</h1>
      </div>

      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
        {metrics.map(({ label, value, accent }) => (
          <div key={label} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderTop: `3px solid ${accent}`, borderRadius: '6px', padding: '1rem 1.1rem' }}>
            <p style={{ margin: 0, fontSize: '10px', fontWeight: 700, color: 'var(--t-text-4)', letterSpacing: '0.06em', textTransform: 'uppercase' }}>{label}</p>
            <p style={{ margin: '6px 0 0', fontSize: '1.75rem', fontWeight: 800, color: accent, lineHeight: 1 }}>{value}</p>
          </div>
        ))}
      </div>

      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', overflow: 'hidden' }}>
        <EngineHealthChart fullHeight />
      </div>
      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', overflow: 'hidden' }}>
        <SensorTrendsChart fullHeight />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {insights.map(({ title, value, note, accent }) => (
          <div key={title} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderLeft: `3px solid ${accent}`, borderRadius: '6px', padding: '1rem 1.1rem' }}>
            <p style={{ margin: 0, fontSize: '10px', color: 'var(--t-text-4)', marginBottom: '4px', textTransform: 'uppercase', letterSpacing: '0.06em', fontWeight: 700 }}>{title}</p>
            <p style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: accent }}>{value}</p>
            <p style={{ margin: '4px 0 0', fontSize: '11px', color: 'var(--t-text-3)' }}>{note}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
