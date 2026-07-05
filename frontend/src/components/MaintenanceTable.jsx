import { maintenanceData } from '../data/mockData';

const cfg = {
  good:    { bar: 'bg-emerald-500', badge: 'text-emerald-400 bg-emerald-400/10', label: 'Good'   },
  warning: { bar: 'bg-amber-500',   badge: 'text-amber-400  bg-amber-400/10',   label: 'Warn'   },
  critical:{ bar: 'bg-red-500',     badge: 'text-red-400    bg-red-400/10',      label: 'Alert'  },
};

export default function MaintenanceTable() {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-800">
        <span className="text-sm font-semibold text-white">Predictive Maintenance</span>
      </div>

      <table className="w-full text-xs">
        <thead>
          <tr className="border-b border-gray-800">
            {['Component', 'Health', 'RUL', 'Recommendation', 'Status'].map((h) => (
              <th key={h} className="px-4 py-2 text-left text-[10px] font-semibold text-gray-600 uppercase tracking-wider">{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {maintenanceData.map((row, i) => {
            const c = cfg[row.severity] ?? cfg.good;
            return (
              <tr key={i} className="border-b border-gray-800/50 last:border-0 hover:bg-gray-800/30 transition-colors">
                <td className="px-4 py-2.5 text-gray-200 font-medium">{row.component}</td>
                <td className="px-4 py-2.5">
                  <div className="flex items-center gap-2">
                    <div className="w-20 h-1 bg-gray-800 rounded-full overflow-hidden">
                      <div className={`h-full rounded-full ${c.bar}`} style={{ width: `${row.health}%` }} />
                    </div>
                    <span className="text-gray-400">{row.health}%</span>
                  </div>
                </td>
                <td className="px-4 py-2.5 text-gray-400 font-mono">{row.rul}</td>
                <td className="px-4 py-2.5 text-gray-500">{row.recommendation}</td>
                <td className="px-4 py-2.5">
                  <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${c.badge}`}>{c.label}</span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
