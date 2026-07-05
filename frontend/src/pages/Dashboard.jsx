import StatsCard        from '../components/StatsCard';
import SensorCard       from '../components/SensorCard';
import EngineHealthChart  from '../components/EngineHealthChart';
import SensorTrendsChart  from '../components/SensorTrendsChart';
import MaintenanceTable   from '../components/MaintenanceTable';
import RecentAlerts       from '../components/RecentAlerts';
import { statsCards, sensorCards } from '../data/mockData';

export default function Dashboard() {
  return (
    <div className="space-y-5">

      {/* Page title */}
      <div>
        <h2 className="text-sm font-semibold text-white">Dashboard</h2>
        <p className="text-[11px] text-gray-600 mt-0.5">GE9X-105B1A · Engine #4 · Live</p>
      </div>

      {/* KPI row */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
        {statsCards.map((card) => <StatsCard key={card.id} {...card} />)}
      </div>

      {/* Live sensors */}
      <section>
        <p className="text-[11px] text-gray-500 mb-2 font-medium uppercase tracking-widest">Live Sensors</p>
        <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-3">
          {sensorCards.map((card) => <SensorCard key={card.id} {...card} />)}
        </div>
      </section>

      {/* Charts */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
        <EngineHealthChart />
        <SensorTrendsChart />
      </div>

      {/* Table + Alerts */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-3">
        <div className="xl:col-span-2"><MaintenanceTable /></div>
        <RecentAlerts />
      </div>

    </div>
  );
}
