import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider }  from './context/ThemeContext';
import Sidebar            from './components/Sidebar';
import Navbar             from './components/Navbar';
import DashboardPage      from './pages/DashboardPage';
import DigitalTwinPage    from './pages/DigitalTwinPage';
import SensorsPage        from './pages/SensorsPage';
import AnalyticsPage      from './pages/AnalyticsPage';
import MaintenancePage    from './pages/MaintenancePage';
import AlertsPage         from './pages/AlertsPage';
import SettingsPage       from './pages/SettingsPage';
import TodoPage           from './pages/TodoPage';

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <div className="min-h-screen font-sans" style={{ background: 'var(--t-bg-page)', color: 'var(--t-text-1)' }}>
          <Sidebar />
          <Navbar />
          <main style={{ paddingLeft: '14rem', paddingTop: '48px', minHeight: '100vh' }}>
            <div style={{ padding: '2rem' }}>
              <Routes>
                <Route path="/"            element={<DashboardPage   />} />
                <Route path="/twin"        element={<DigitalTwinPage />} />
                <Route path="/sensors"     element={<SensorsPage     />} />
                <Route path="/analytics"   element={<AnalyticsPage   />} />
                <Route path="/maintenance" element={<MaintenancePage />} />
                <Route path="/alerts"      element={<AlertsPage      />} />
                <Route path="/settings"    element={<SettingsPage    />} />
                <Route path="/todo"        element={<TodoPage        />} />
              </Routes>
            </div>
          </main>
        </div>
      </BrowserRouter>
    </ThemeProvider>
  );
}
