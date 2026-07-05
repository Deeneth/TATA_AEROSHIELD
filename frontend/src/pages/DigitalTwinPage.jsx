import { Cpu, Zap, Wind, Thermometer } from 'lucide-react';

const parts = [
  { label: 'Fan',        icon: Wind,        health: 94, status: 'green',  note: 'Optimal blade clearance, no wear detected'   },
  { label: 'Compressor', icon: Zap,         health: 85, status: 'green',  note: 'Stage 12 bleed nominal, efficiency 92%'       },
  { label: 'Combustor',  icon: Thermometer, health: 79, status: 'yellow', note: 'Liner temperature slightly elevated — monitor' },
  { label: 'Turbine',    icon: Cpu,         health: 91, status: 'green',  note: 'HPT & LPT within spec, tip clearance normal'  },
];

const stages = ['Intake', 'Fan', 'Compressor', 'Combustor', 'Turbine', 'Exhaust'];
const stageHealth = { Fan: '94%', Compressor: '85%', Combustor: '79%', Turbine: '91%' };

const barColor  = { green: '#059669', yellow: '#d97706', red: '#dc2626' };
const textColor = { green: '#059669', yellow: '#d97706', red: '#dc2626' };

export default function DigitalTwinPage() {
  return (
    <div className="space-y-6">
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
          <span style={{ background: '#2563eb', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>SIMULATION</span>
          <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>GE9X-105B1A · Engine #4</span>
        </div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)' }}>DIGITAL TWIN</h1>
      </div>

      {/* Engine cross-section schematic */}
      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '1.25rem' }}>
        <p style={{ margin: '0 0 1rem', fontSize: '10px', color: 'var(--t-text-4)', textTransform: 'uppercase', letterSpacing: '0.08em', fontWeight: 700 }}>Engine Cross-Section</p>
        <div style={{ display: 'flex', alignItems: 'stretch', gap: 0, overflowX: 'auto', paddingBottom: '0.5rem', justifyContent: 'space-between' }}>
          {stages.map((stage, i, arr) => (
            <div key={stage} style={{ display: 'flex', alignItems: 'center', flex: 1 }}>
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.5rem', width: '100%', padding: '0 0.4rem' }}>
                <div style={{
                  borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontWeight: 600, fontSize: '12px', width: '100%', padding: '1.1rem 0',
                  ...(stage === 'Combustor'
                    ? { border: '1px solid rgba(217,119,6,0.4)', background: 'rgba(217,119,6,0.1)', color: '#d97706' }
                    : stage === 'Fan' || stage === 'Turbine'
                      ? { border: '1px solid rgba(37,99,235,0.3)', background: 'rgba(37,99,235,0.06)', color: '#2563eb' }
                      : { border: '1px solid var(--t-border)', background: 'var(--t-bg-sub)', color: 'var(--t-text-3)' }),
                }}>
                  {stage}
                </div>
                <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>{stageHealth[stage] ?? '—'}</span>
              </div>
              {i < arr.length - 1 && (
                <div style={{ width: '1rem', height: '1px', background: 'var(--t-border)', flexShrink: 0 }} />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Component cards */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        {parts.map(({ label, icon: Icon, health, status, note }) => (
          <div key={label} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderTop: `3px solid ${barColor[status]}`, borderRadius: '6px', padding: '1.1rem 1.25rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                <div style={{ width: 34, height: 34, borderRadius: '6px', background: 'rgba(37,99,235,0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Icon size={16} color="#2563eb" />
                </div>
                <span style={{ fontSize: '14px', fontWeight: 700, color: 'var(--t-text-1)' }}>{label}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <span style={{ width: 8, height: 8, borderRadius: '50%', background: barColor[status], display: 'inline-block' }} />
                <span style={{ fontSize: '13px', fontWeight: 700, color: textColor[status] }}>{health}%</span>
              </div>
            </div>

            <div style={{ marginBottom: '0.75rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', marginBottom: '4px' }}>
                <span style={{ color: 'var(--t-text-3)' }}>Component Health</span>
                <span style={{ color: 'var(--t-text-2)', fontWeight: 600 }}>{health}%</span>
              </div>
              <div style={{ height: 7, background: 'var(--t-bg-sub)', borderRadius: 99, overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${health}%`, background: barColor[status], borderRadius: 99, transition: 'width 0.5s' }} />
              </div>
            </div>

            <p style={{ margin: 0, fontSize: '12px', color: 'var(--t-text-3)' }}>{note}</p>
          </div>
        ))}
      </div>

      {/* Live parameters */}
      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '1.1rem 1.25rem' }}>
        <p style={{ margin: '0 0 1rem', fontSize: '10px', color: 'var(--t-text-4)', textTransform: 'uppercase', letterSpacing: '0.08em', fontWeight: 700 }}>Live Engine Parameters</p>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-5">
          {[
            { label: 'Overall Pressure Ratio', value: '22.5 : 1'  },
            { label: 'Mass Air Flow',          value: '1,940 kg/s' },
            { label: 'Bypass Ratio',           value: '10 : 1'    },
            { label: 'Turbine Entry Temp',     value: '1,430°C'   },
            { label: 'N1 Speed',               value: '97.2%'     },
            { label: 'N2 Speed',               value: '91.4%'     },
            { label: 'EGT Margin',             value: '+58°C'     },
            { label: 'Thrust Setting',         value: 'Climb'     },
          ].map(({ label, value }) => (
            <div key={label}>
              <p style={{ margin: 0, fontSize: '10px', color: 'var(--t-text-4)', marginBottom: '3px' }}>{label}</p>
              <p style={{ margin: 0, fontSize: '14px', color: 'var(--t-text-1)', fontWeight: 700 }}>{value}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
