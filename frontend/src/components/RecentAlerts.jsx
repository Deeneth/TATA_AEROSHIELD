import { AlertTriangle, Info, XCircle } from 'lucide-react';
import { alertsData } from '../data/mockData';

const cfg = {
  critical: { icon: XCircle,       color: 'text-red-400',   border: 'border-l-red-500',   label: 'Critical' },
  warning:  { icon: AlertTriangle, color: 'text-amber-400', border: 'border-l-amber-500', label: 'Warning'  },
  info:     { icon: Info,          color: 'text-blue-400',  border: 'border-l-blue-600',  label: 'Info'     },
};

export default function RecentAlerts() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-800">
        <span className="text-sm font-semibold text-white">Recent Alerts</span>
      </div>

      <ul className="divide-y divide-gray-800/60">
        {alertsData.map((alert) => {
          const c = cfg[alert.severity];
          const Icon = c.icon;
          return (
            <li key={alert.id} className={`flex items-start gap-3 px-4 py-3 border-l-2 ${c.border}`}>
              <Icon size={13} className={`${c.color} mt-0.5 shrink-0`} />
              <div className="flex-1 min-w-0">
                <p className="text-xs text-gray-300 leading-snug">{alert.message}</p>
                <p className="text-[10px] text-gray-600 mt-0.5">{alert.time}</p>
              </div>
              <span className={`text-[10px] font-semibold shrink-0 ${c.color}`}>{c.label}</span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
