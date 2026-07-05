import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, BarChart2, TrendingUp,
  FolderOpen, Users, FileText,
  Cpu, CheckSquare,
} from 'lucide-react';

const mainMenu = [
  { to: '/',          icon: LayoutDashboard, label: 'Dashboard'   },
  { to: '/twin',      icon: BarChart2,       label: 'Overview'    },
  { to: '/analytics', icon: TrendingUp,      label: 'Analytics'   },
];
const general = [
  { to: '/sensors',     icon: FolderOpen,  label: 'Sensors'     },
  { to: '/maintenance', icon: Users,       label: 'Maintenance' },
  { to: '/alerts',      icon: FileText,    label: 'Alerts'      },
  { to: '/todo',        icon: CheckSquare, label: 'Todo'        },
];


/* NavItem uses CSS class .t-nav-item (defined in index.css) for
   hover + active states driven by CSS variables — no JS needed */
function NavItem({ to, icon: Icon, label }) {
  return (
    <NavLink
      to={to}
      end={to === '/'}
      className={({ isActive }) => `t-nav-item${isActive ? ' active' : ''}`}
    >
      <Icon size={14} />
      <span>{label}</span>
    </NavLink>
  );
}

function SectionLabel({ children }) {
  return (
    <p style={{
      margin: '1rem 0 0.2rem', padding: '0 0.75rem',
      fontSize: '9px', fontWeight: 700, letterSpacing: '0.1em',
      textTransform: 'uppercase', color: 'var(--t-text-4)',
    }}>
      {children}
    </p>
  );
}

export default function Sidebar() {
  return (
    <aside style={{
      position: 'fixed', left: 0, top: 0,
      height: '100vh', width: '14rem',
      display: 'flex', flexDirection: 'column',
      background: 'var(--t-bg-sidebar)',
      borderRight: '1px solid var(--t-border)',
      zIndex: 50,
    }}>
      {/* Logo */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.625rem', padding: '1rem', borderBottom: '1px solid var(--t-border)' }}>
        <div style={{ width: 30, height: 30, borderRadius: '6px', background: 'var(--t-brand-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
          <Cpu size={15} color="#f59e0b" />
        </div>
        <div>
          <p style={{ margin: 0, fontSize: '13px', fontWeight: 800, color: 'var(--t-text-1)', lineHeight: 1 }}>AeroShield </p>
          <p style={{ margin: 0, fontSize: '9px', color: 'var(--t-text-4)', letterSpacing: '0.06em' }}>ADMIN PANEL</p>
        </div>
      </div>

      {/* Navigation */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '0.25rem 0.5rem 0.5rem' }}>
        <SectionLabel>Main Menu</SectionLabel>
        {mainMenu.map(item => <NavItem key={item.to} {...item} />)}

        <SectionLabel>General</SectionLabel>
        {general.map(item => <NavItem key={item.to} {...item} />)}


      </div>

   
    </aside>
  );
}
