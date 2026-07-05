export default function SettingsPage() {
  return (
    <div className="space-y-6">
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
          <span style={{ background: '#6b7280', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>CONFIG</span>
          <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>Dashboard preferences</span>
        </div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)' }}>SETTINGS</h1>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        <section style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '1.1rem 1.25rem' }}>
          <h3 style={{ margin: '0 0 0.75rem', fontSize: '11px', fontWeight: 700, color: 'var(--t-text-2)', textTransform: 'uppercase', letterSpacing: '0.07em' }}>General</h3>
          {[
            { label: 'Engine ID',    value: 'GE9X-105B1A · Engine #4' },
            { label: 'Fleet',        value: 'Boeing 777X'             },
            { label: 'Data Source',  value: 'Digital Twin API v3.1'   },
            { label: 'Refresh Rate', value: 'Every 2 seconds'         },
            { label: 'Timezone',     value: 'UTC+5:30'                },
            { label: 'Unit System',  value: 'Metric'                  },
          ].map(({ label, value }) => (
            <div key={label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.65rem 0', borderBottom: '1px solid var(--t-separator)' }}>
              <span style={{ fontSize: '13px', color: 'var(--t-text-3)' }}>{label}</span>
              <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--t-text-1)' }}>{value}</span>
            </div>
          ))}
        </section>

        <section style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '1.1rem 1.25rem' }}>
          <h3 style={{ margin: '0 0 0.75rem', fontSize: '11px', fontWeight: 700, color: 'var(--t-text-2)', textTransform: 'uppercase', letterSpacing: '0.07em' }}>Alert Thresholds</h3>
          {[
            { param: 'Temperature Warning',  threshold: '> 700°C',    color: '#d97706' },
            { param: 'Temperature Critical', threshold: '> 750°C',    color: '#dc2626' },
            { param: 'Vibration Warning',    threshold: '> 1.8 mm/s', color: '#d97706' },
            { param: 'Vibration Critical',   threshold: '> 2.5 mm/s', color: '#dc2626' },
            { param: 'Oil Pressure Low',     threshold: '< 35 PSI',   color: '#d97706' },
            { param: 'RPM Overspeed',        threshold: '> 9,500',    color: '#dc2626' },
          ].map(({ param, threshold, color }) => (
            <div key={param} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.65rem 0', borderBottom: '1px solid var(--t-separator)' }}>
              <span style={{ fontSize: '13px', color: 'var(--t-text-3)' }}>{param}</span>
              <span style={{ fontSize: '13px', fontWeight: 700, fontFamily: 'monospace', color }}>{threshold}</span>
            </div>
          ))}
        </section>
      </div>

      <section style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '1.1rem 1.25rem' }}>
        <h3 style={{ margin: '0 0 0.75rem', fontSize: '11px', fontWeight: 700, color: 'var(--t-text-2)', textTransform: 'uppercase', letterSpacing: '0.07em' }}>About</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {[
            { label: 'Version',              value: '1.0.0',     color: 'var(--t-text-2)' },
            { label: 'AI Engine',            value: 'v3.1',      color: 'var(--t-text-2)' },
            { label: 'Confidence Threshold', value: '90%',       color: 'var(--t-text-2)' },
            { label: 'Data Retention',       value: '30 days',   color: 'var(--t-text-2)' },
            { label: 'Last Updated',         value: 'Today',     color: 'var(--t-text-2)' },
            { label: 'Status',               value: 'Connected', color: '#059669'          },
          ].map(({ label, value, color }) => (
            <div key={label} style={{ fontSize: '13px', color: 'var(--t-text-3)' }}>
              {label}: <span style={{ fontWeight: 600, color }}>{value}</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
