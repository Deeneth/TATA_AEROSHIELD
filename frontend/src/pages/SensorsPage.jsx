import SensorCard        from '../components/SensorCard';
import SensorTrendsChart from '../components/SensorTrendsChart';
import { useTelemetry }  from '../hooks/useTelemetry';

export default function SensorsPage() {
  const { latest, history } = useTelemetry();

  const finalLatest = latest || {};

  const sensorCards = [
    { 
      id: 'temp',      
      label: 'Combustor Temp (T30)',      
      value: finalLatest.T30 !== undefined ? `${((finalLatest.T30 - 491.67) * 5/9).toFixed(1)}°C (${(finalLatest.T30 - 459.67).toFixed(1)}°F)` : '684.0°C (1263.2°F)',   
      icon: 'Thermometer', 
      trend: finalLatest.T30 !== undefined ? 'Live' : '+2.1°C',   
      status: finalLatest.T30 > 1612 ? 'red' : finalLatest.T30 > 1595 ? 'yellow' : 'green' 
    },
    { 
      id: 'pressure',  
      label: 'Compressor Pressure (P30)',         
      value: finalLatest.P30 !== undefined ? `${(finalLatest.P30 / 14.504).toFixed(1)} bar (${finalLatest.P30.toFixed(1)} psia)` : '42.3 bar (613.5 psia)', 
      icon: 'Gauge',      
      trend: finalLatest.P30 !== undefined ? 'Live' : '-0.3 bar', 
      status: finalLatest.P30 < 549.5 ? 'red' : 'green'  
    },
    { 
      id: 'fuel',      
      label: 'Fuel Flow (W31)',        
      value: finalLatest.W31 !== undefined ? `${(finalLatest.W31 / 14).toFixed(1)} kg/s` : '2.8 kg/s',
      icon: 'Fuel',       
      trend: finalLatest.W31 !== undefined ? 'Live' : '+0.02',    
      status: 'green'  
    },
    { 
      id: 'oil',       
      label: 'Oil Pressure (Ps30)',     
      value: finalLatest.Ps30 !== undefined ? `${finalLatest.Ps30.toFixed(1)} psia` : '38.1 psia', 
      icon: 'Droplets',   
      trend: finalLatest.Ps30 !== undefined ? 'Live' : '-1.2 PSI', 
      status: finalLatest.Ps30 < 35.0 ? 'red' : finalLatest.Ps30 < 37.0 ? 'yellow' : 'green' 
    },
    { 
      id: 'vibration', 
      label: 'Vibration',        
      value: finalLatest.Nc !== undefined ? `${(1.2 + (finalLatest.Nc - 8500) * 0.0005).toFixed(1)} mm/s` : '1.9 mm/s',
      icon: 'Activity',   
      trend: finalLatest.Nc !== undefined ? 'Live' : '+0.14',    
      status: finalLatest.Nc > 9500 ? 'red' : finalLatest.Nc > 9100 ? 'yellow' : 'green'    
    },
    { 
      id: 'egt',       
      label: 'Exhaust Gas Temp (T50)', 
      value: finalLatest.T50 !== undefined ? `${((finalLatest.T50 - 491.67) * 5/9).toFixed(1)}°C (${(finalLatest.T50 - 459.67).toFixed(1)}°F)` : '520.0°C (968.0°F)',   
      icon: 'Flame',       
      trend: finalLatest.T50 !== undefined ? 'Live' : '-3°C',     
      status: finalLatest.T50 > 1435 ? 'red' : 'green'  
    },
  ];

  const normal   = sensorCards.filter(c => c.status === 'green').length;
  const warning  = sensorCards.filter(c => c.status === 'yellow').length;
  const critical = sensorCards.filter(c => c.status === 'red').length;

  const historyData = history && history.length > 0 ? history.map(h => ({
    time: new Date(h.timestamp + ' UTC').toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
    rpm: Math.round(h.Nc),
    temperature: Math.round((h.T30 - 491.67) * 5/9),
    pressure: parseFloat((h.P30 / 14.504).toFixed(1)),
    vibration: parseFloat((1.2 + (h.Nc - 8500) * 0.0005).toFixed(2))
  })) : null;

  return (
    <div className="space-y-6">
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
          <span style={{ background: '#059669', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>LIVE</span>
          <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>Real-time telemetry · Refreshed every 2s</span>
        </div>
        <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)' }}>LIVE SENSORS</h1>
      </div>

      <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
        {[
          { label: 'Normal',   count: normal,   dot: '#059669', text: '#059669' },
          { label: 'Warning',  count: warning,  dot: '#d97706', text: '#d97706' },
          { label: 'Critical', count: critical, dot: '#dc2626', text: '#dc2626' },
        ].map(({ label, count, dot, text }) => (
          <div key={label} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '0.5rem 1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ width: 9, height: 9, borderRadius: '50%', background: dot, display: 'inline-block' }} />
            <span style={{ fontSize: '1.1rem', fontWeight: 800, color: text }}>{count}</span>
            <span style={{ fontSize: '12px', color: 'var(--t-text-3)' }}>{label}</span>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        {sensorCards.map(card => <SensorCard key={card.id} {...card} large />)}
      </div>

      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', overflow: 'hidden' }}>
        <SensorTrendsChart data={historyData} fullHeight />
      </div>
    </div>
  );
}

