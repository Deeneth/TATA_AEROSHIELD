import { maintenanceData } from '../data/mockData';

const cfg = {
  good:    { bar: '#059669', badge: { color: '#065f46', bg: '#d1fae5', border: '#6ee7b7' }, label: 'Good'    },
  warning: { bar: '#d97706', badge: { color: '#92400e', bg: '#fef3c7', border: '#fde68a' }, label: 'Warning' },
  critical:{ bar: '#dc2626', badge: { color: '#991b1b', bg: '#fee2e2', border: '#fca5a5' }, label: 'Critical'},
};

const HealthBar = ({ value, color }) => (
  <div>
    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', marginBottom: '4px' }}>
      <span style={{ color: 'var(--t-text-3)' }}>Health</span>
      <span style={{ color: 'var(--t-text-1)', fontWeight: 700 }}>{value}%</span>
    </div>
    <div style={{ height: 7, background: 'var(--t-bg-sub)', borderRadius: 99, overflow: 'hidden' }}>
      <div style={{ height: '100%', width: `${value}%`, background: color, borderRadius: 99, transition: 'width 0.5s' }} />
    </div>
  </div>
);

export default function MaintenancePage() {
  const warn = maintenanceData.filter(r => r.severity === 'warning').length;
  const ok   = maintenanceData.length - warn;

  return (
    <div className="space-y-6">
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
          <span style={{ background: '#ef4444', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>AI</span>
          <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>Predictive Analytics</span>
        </div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)' }}>MAINTENANCE</h1>
      </div>

      <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
        {[
          { label: 'Components OK',  count: ok,   dot: '#059669', text: '#059669' },
          { label: 'Need Attention', count: warn,  dot: '#d97706', text: '#d97706' },
        ].map(({ label, count, dot, text }) => (
          <div key={label} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '0.5rem 1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ width: 9, height: 9, borderRadius: '50%', background: dot, display: 'inline-block' }} />
            <span style={{ fontSize: '1.1rem', fontWeight: 800, color: text }}>{count}</span>
            <span style={{ fontSize: '12px', color: 'var(--t-text-3)' }}>{label}</span>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        {maintenanceData.map((row, i) => {
          const c = cfg[row.severity] ?? cfg.good;
          return (
            <div key={i} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderTop: `3px solid ${c.bar}`, borderRadius: '6px', padding: '1.1rem 1.25rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                <h3 style={{ margin: 0, fontSize: '14px', fontWeight: 700, color: 'var(--t-text-1)' }}>{row.component}</h3>
                <span style={{ fontSize: '10px', fontWeight: 700, padding: '2px 9px', borderRadius: '4px', color: c.badge.color, background: c.badge.bg, border: `1px solid ${c.badge.border}` }}>
                  {c.label}
                </span>
              </div>

              <HealthBar value={row.health} color={c.bar} />

              <div className="grid grid-cols-2 gap-3 mt-3">
                <div style={{ background: 'var(--t-bg-sub)', border: '1px solid var(--t-border)', borderRadius: '5px', padding: '0.65rem 0.85rem' }}>
                  <p style={{ margin: 0, fontSize: '10px', color: 'var(--t-text-4)', marginBottom: '3px' }}>Remaining Life</p>
                  <p style={{ margin: 0, fontSize: '13px', fontWeight: 700, color: 'var(--t-text-1)', fontFamily: 'monospace' }}>{row.rul}</p>
                </div>
                <div style={{ background: 'var(--t-bg-sub)', border: '1px solid var(--t-border)', borderRadius: '5px', padding: '0.65rem 0.85rem' }}>
                  <p style={{ margin: 0, fontSize: '10px', color: 'var(--t-text-4)', marginBottom: '3px' }}>Recommendation</p>
                  <p style={{ margin: 0, fontSize: '12px', fontWeight: 500, color: 'var(--t-text-2)' }}>{row.recommendation}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
