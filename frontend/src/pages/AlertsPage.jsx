import { AlertTriangle, Info, XCircle, Clock } from 'lucide-react';
import { useTelemetry } from '../hooks/useTelemetry';
import { alertsData } from '../data/mockData';

const cfg = {
  critical: { icon: XCircle,       color: '#dc2626', bg: '#fee2e2', border: '#fca5a5', label: 'Critical', leftBorder: '#dc2626' },
  warning:  { icon: AlertTriangle, color: '#d97706', bg: '#fef3c7', border: '#fde68a', label: 'Warning',  leftBorder: '#d97706' },
  info:     { icon: Info,          color: '#2563eb', bg: '#dbeafe', border: '#bfdbfe', label: 'Info',     leftBorder: '#3b82f6' },
};

const defaultAlerts = [
  ...alertsData,
  { id: 5, time: '08:22 AM', message: 'RPM stabilised after brief overspeed event',        severity: 'info' },
  { id: 6, time: '07:55 AM', message: 'Exhaust gas temperature within normal limits',       severity: 'info' },
  { id: 7, time: '07:30 AM', message: 'AI model retrained — Bearing RUL estimate updated', severity: 'info' },
];

export default function AlertsPage() {
  const { events } = useTelemetry();

  const allAlerts = events && events.length > 0 ? events.map(e => ({
    id: e.id,
    time: new Date(e.timestamp + ' UTC').toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
    message: e.description,
    severity: e.severity.toLowerCase() === 'critical' ? 'critical' : e.severity.toLowerCase() === 'warning' ? 'warning' : 'info'
  })) : defaultAlerts;

  const critical = allAlerts.filter(a => a.severity === 'critical').length;
  const warning  = allAlerts.filter(a => a.severity === 'warning').length;

  return (
    <div className="space-y-6">
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
          <span style={{ background: '#ef4444', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>LIVE</span>
          <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>System Notifications</span>
        </div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)' }}>ALERTS</h1>
      </div>

      <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
        {[
          { label: 'Critical', count: critical,        dot: '#dc2626', text: '#dc2626' },
          { label: 'Warning',  count: warning,          dot: '#d97706', text: '#d97706' },
          { label: 'Total',    count: allAlerts.length, dot: '#6b7280', text: 'var(--t-text-2)' },
        ].map(({ label, count, dot, text }) => (
          <div key={label} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '0.5rem 1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ width: 9, height: 9, borderRadius: '50%', background: dot, display: 'inline-block' }} />
            <span style={{ fontSize: '1.1rem', fontWeight: 800, color: text }}>{count}</span>
            <span style={{ fontSize: '12px', color: 'var(--t-text-3)' }}>{label}</span>
          </div>
        ))}
      </div>

      <div className="space-y-3">
        {allAlerts.map(alert => {
          const c = cfg[alert.severity];
          const Icon = c.icon;
          return (
            <div key={alert.id} style={{
              background: 'var(--t-bg-card)', border: '1px solid var(--t-border)',
              borderLeft: `3px solid ${c.leftBorder}`,
              borderRadius: '6px', padding: '0.9rem 1.25rem',
              display: 'flex', alignItems: 'flex-start', gap: '1rem',
            }}>
              <div style={{ width: 34, height: 34, borderRadius: '6px', background: c.bg, border: `1px solid ${c.border}`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <Icon size={16} color={c.color} />
              </div>
              <div style={{ flex: 1 }}>
                <p style={{ margin: 0, fontSize: '13px', color: 'var(--t-text-1)', fontWeight: 500 }}>{alert.message}</p>
                <div style={{ display: 'flex', alignItems: 'center', gap: '4px', marginTop: '4px' }}>
                  <Clock size={10} color="var(--t-text-4)" />
                  <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>{alert.time}</span>
                </div>
              </div>
              <span style={{ fontSize: '10px', fontWeight: 700, padding: '2px 9px', borderRadius: '4px', background: c.bg, color: c.color, border: `1px solid ${c.border}`, whiteSpace: 'nowrap', flexShrink: 0 }}>
                {c.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
