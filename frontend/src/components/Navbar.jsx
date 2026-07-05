import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { Bell, Sun, Moon } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useTelemetry } from '../hooks/useTelemetry';

const pageTitles = {
  '/':            'Dashboard',
  '/twin':        'Digital Twin',
  '/sensors':     'Live Sensors',
  '/analytics':   'Analytics',
  '/maintenance': 'Predictive Maintenance',
  '/alerts':      'Alerts',
  '/settings':    'Settings',
  '/todo':        'Todo',
};

export default function Navbar() {
  const { isLive } = useTelemetry();
  const [time, setTime] = useState('');
  const location  = useLocation();
  const { isDark, toggle } = useTheme();
  const title = pageTitles[location.pathname] ?? 'Dashboard';

  useEffect(() => {
    const tick = () =>
      setTime(new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' }));
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <header style={{
      position: 'fixed', top: 0, left: '14rem', right: 0, height: '48px',
      background: 'var(--t-bg-card)',
      borderBottom: '1px solid var(--t-border)',
      display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      padding: '0 1.25rem', zIndex: 40,
    }}>
      {/* Breadcrumb */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
        <span style={{ fontSize: '11px', color: 'var(--t-text-4)' }}>Admin Panel</span>
        <span style={{ color: 'var(--t-text-4)' }}>›</span>
        <span style={{ fontSize: '13px', fontWeight: 700, color: 'var(--t-text-1)' }}>{title}</span>
      </div>

      {/* Right controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
        {/* Connection status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '11px', color: isLive ? '#059669' : '#6b7280' }}>
          <span style={{ width: 7, height: 7, borderRadius: '50%', background: isLive ? '#059669' : '#6b7280', display: 'inline-block' }} />
          {isLive ? 'Live' : 'Demo Data'}
        </div>

        {/* Clock */}
        <span style={{ fontSize: '11px', color: 'var(--t-text-4)', fontFamily: 'monospace' }}>{time}</span>

        {/* 🌙/☀️ Theme toggle */}
        <button
          onClick={toggle}
          title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          style={{
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            width: 30, height: 30, borderRadius: '6px',
            background: isDark ? 'rgba(245,158,11,0.15)' : 'rgba(99,102,241,0.1)',
            border: isDark ? '1px solid rgba(245,158,11,0.3)' : '1px solid rgba(99,102,241,0.2)',
            cursor: 'pointer', transition: 'all 0.2s',
          }}
        >
          {isDark
            ? <Sun size={14} color="#f59e0b" />
            : <Moon size={14} color="#6366f1" />
          }
        </button>

        {/* Bell */}
        <button style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0, display: 'flex', position: 'relative' }}>
          <Bell size={16} color="var(--t-text-3)" />
          <span style={{ position: 'absolute', top: -3, right: -3, width: 7, height: 7, background: '#ef4444', borderRadius: '50%', border: '1.5px solid var(--t-bg-card)' }} />
        </button>

        {/* Avatar */}
        <div style={{ width: 28, height: 28, borderRadius: '50%', background: 'var(--t-brand-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '10px', fontWeight: 800, color: '#f59e0b', cursor: 'pointer' }}>
          AE
        </div>
      </div>
    </header>
  );
}
