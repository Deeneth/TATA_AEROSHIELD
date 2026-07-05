const colorMap = {
  green:  '#059669',
  blue:   '#2563eb',
  yellow: '#d97706',
  red:    '#dc2626',
};

export default function StatsCard({ label, value, sub, color }) {
  const accent = colorMap[color] ?? '#6b7280';
  return (
    <div style={{
      background: 'var(--t-bg-card)',
      border: '1px solid var(--t-border)',
      borderTop: `3px solid ${accent}`,
      borderRadius: '6px',
      padding: '1rem 1.1rem',
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '6px' }}>
        <span style={{ width: 7, height: 7, borderRadius: '50%', background: accent, display: 'inline-block' }} />
        <span style={{ fontSize: '10px', color: 'var(--t-text-4)', textTransform: 'uppercase', letterSpacing: '0.07em', fontWeight: 700 }}>{label}</span>
      </div>
      <span style={{ fontSize: '2rem', fontWeight: 800, color: accent, lineHeight: 1, display: 'block' }}>{value}</span>
      <span style={{ fontSize: '11px', color: 'var(--t-text-4)', marginTop: '4px', display: 'block' }}>{sub}</span>
    </div>
  );
}
