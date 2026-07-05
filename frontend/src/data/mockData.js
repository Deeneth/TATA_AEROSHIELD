const now = Date.now();

export const healthData = Array.from({ length: 24 }, (_, i) => ({
  time: new Date(now - (23 - i) * 150000).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
  health: Math.round(82 + Math.sin(i * 0.4) * 6 + Math.random() * 2),
}));

export const sensorTrendsData = Array.from({ length: 16 }, (_, i) => ({
  time: new Date(now - (15 - i) * 120000).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
  rpm: Math.round(8200 + Math.sin(i * 0.5) * 400 + Math.random() * 100),
  temperature: Math.round(680 + Math.cos(i * 0.4) * 30 + Math.random() * 10),
  pressure: Math.round(42 + Math.sin(i * 0.3) * 4 + Math.random() * 2),
  vibration: parseFloat((1.8 + Math.sin(i * 0.6) * 0.4 + Math.random() * 0.1).toFixed(2)),
}));

export const statsCards = [
  { id: 1, label: 'Engine Health', value: '87.00%',      sub: '+1.2% last hr',     trend: 'up',      color: 'green' },
  { id: 2, label: 'Useful Life',   value: '1,842 hrs', sub: 'Remaining',         trend: 'neutral', color: 'blue'  },
  { id: 3, label: 'Current RPM',   value: '8,340',    sub: 'Normal range',       trend: 'neutral', color: 'blue'  },
  { id: 4, label: 'AI Status',     value: 'Normal',   sub: '94% confidence',     trend: 'up',      color: 'green' },
];

export const sensorCards = [
  { id: 'temp',      label: 'Temperature',      value: '684°C',   icon: 'Thermometer', trend: '+2.1°C',   status: 'yellow' },
  { id: 'pressure',  label: 'Pressure',         value: '42.3 bar', icon: 'Gauge',      trend: '-0.3 bar', status: 'green'  },
  { id: 'fuel',      label: 'Fuel Flow',        value: '2.84 kg/s',icon: 'Fuel',       trend: '+0.02',    status: 'green'  },
  { id: 'oil',       label: 'Oil Pressure',     value: '38.1 PSI', icon: 'Droplets',   trend: '-1.2 PSI', status: 'yellow' },
  { id: 'vibration', label: 'Vibration',        value: '1.94 mm/s',icon: 'Activity',   trend: '+0.14',    status: 'red'    },
  { id: 'egt',       label: 'Exhaust Gas Temp', value: '520°C',   icon: 'Flame',       trend: '-3°C',     status: 'green'  },
];

export const maintenanceData = [
  { component: 'Bearing Assembly', health: 72, rul: '320 hrs', recommendation: 'Schedule Inspection', severity: 'warning' },
  { component: 'Compressor Blade', health: 85, rul: '640 hrs', recommendation: 'Monitor Closely',      severity: 'good'    },
  { component: 'Turbine Disc',     health: 91, rul: '1,100 hrs',recommendation: 'No Action Required', severity: 'good'    },
  { component: 'Fuel Injector',    health: 78, rul: '480 hrs', recommendation: 'Preventive Check',     severity: 'warning' },
];

export const alertsData = [
  { id: 1, time: '10:04 AM', message: 'Vibration exceeded threshold — Bearing Assembly', severity: 'critical' },
  { id: 2, time: '09:51 AM', message: 'Temperature spike in combustion chamber',          severity: 'warning'  },
  { id: 3, time: '09:32 AM', message: 'Oil pressure drop — within acceptable limits',     severity: 'info'     },
  { id: 4, time: '08:47 AM', message: 'Fuel flow normalised after transient event',       severity: 'warning'  },
];
