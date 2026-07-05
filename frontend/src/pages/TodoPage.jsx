import { useState } from 'react';
import { Clock, AlertCircle, ListChecks, Plus, Trash2, CheckCircle2, Circle, LayoutGrid } from 'lucide-react';

const INITIAL_TASKS = [
  { id: 1,  title: 'Review engine telemetry report',        category: 'Reports',     status: 'done',        priority: 'high'   },
  { id: 2,  title: 'Update sensor calibration parameters',  category: 'Sensors',     status: 'in-progress', priority: 'high'   },
  { id: 3,  title: 'Schedule Q3 maintenance window',        category: 'Maintenance', status: 'todo',        priority: 'medium' },
  { id: 4,  title: 'Validate digital twin model accuracy',  category: 'Analytics',   status: 'in-progress', priority: 'high'   },
  { id: 5,  title: 'Document alert threshold changes',      category: 'Alerts',      status: 'todo',        priority: 'low'    },
  { id: 6,  title: 'Export monthly performance data',       category: 'Reports',     status: 'done',        priority: 'medium' },
  { id: 7,  title: 'Fix temperature sensor drift issue',    category: 'Sensors',     status: 'overdue',     priority: 'high'   },
  { id: 8,  title: 'Prepare fleet health summary slides',   category: 'Reports',     status: 'todo',        priority: 'medium' },
  { id: 9,  title: 'Audit user access permissions',         category: 'Settings',    status: 'overdue',     priority: 'low'    },
  { id: 10, title: 'Optimise data refresh rate pipeline',   category: 'Analytics',   status: 'done',        priority: 'medium' },
];

const FILTERS = ['All', 'Todo', 'In Progress', 'Done', 'Overdue'];

const STATUS_META = {
  'todo':        { label: 'Todo',        color: '#6b7280', bg: 'rgba(107,114,128,0.12)', border: '#d1d5db' },
  'in-progress': { label: 'In Progress', color: '#d97706', bg: 'rgba(217,119,6,0.12)',   border: '#fde68a' },
  'done':        { label: 'Done',        color: '#059669', bg: 'rgba(5,150,105,0.12)',   border: '#6ee7b7' },
  'overdue':     { label: 'Overdue',     color: '#dc2626', bg: 'rgba(220,38,38,0.12)',   border: '#fca5a5' },
};

const PRIORITY_COLOR = { high: '#dc2626', medium: '#d97706', low: '#059669' };

function filterKey(f) {
  return f === 'All' ? null : f === 'In Progress' ? 'in-progress' : f.toLowerCase();
}

export default function TodoPage() {
  const [tasks, setTasks]       = useState(INITIAL_TASKS);
  const [filter, setFilter]     = useState('All');
  const [newTitle, setNewTitle] = useState('');

  const total      = tasks.length;
  const done       = tasks.filter(t => t.status === 'done').length;
  const inProgress = tasks.filter(t => t.status === 'in-progress').length;
  const overdue    = tasks.filter(t => t.status === 'overdue').length;
  const pct        = total ? Math.round((done / total) * 100) : 0;

  const fKey    = filterKey(filter);
  const visible = fKey ? tasks.filter(t => t.status === fKey) : tasks;

  function toggle(id) {
    setTasks(prev => prev.map(t => t.id === id ? { ...t, status: t.status === 'done' ? 'todo' : 'done' } : t));
  }
  function remove(id) { setTasks(prev => prev.filter(t => t.id !== id)); }
  function addTask(e) {
    e.preventDefault();
    if (!newTitle.trim()) return;
    setTasks(prev => [{ id: Date.now(), title: newTitle.trim(), category: 'General', status: 'todo', priority: 'medium' }, ...prev]);
    setNewTitle('');
  }

  return (
    <div style={{ fontFamily: "'Inter', sans-serif" }}>
      {/* Header */}
      <div style={{ borderBottom: '1px solid var(--t-border)', paddingBottom: '0.75rem', marginBottom: '1.25rem' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '4px' }}>
              <span style={{ background: '#ef4444', color: '#fff', fontSize: '9px', fontWeight: 800, letterSpacing: '0.1em', padding: '2px 7px', borderRadius: '3px' }}>ADMIN PANEL</span>
            </div>
            <h1 style={{ margin: 0, fontSize: '1.5rem', fontWeight: 800, color: 'var(--t-text-1)', letterSpacing: '-0.02em' }}>TODO DASHBOARD</h1>
          </div>
          <div style={{ textAlign: 'right' }}>
            <p style={{ margin: 0, fontSize: '11px', color: 'var(--t-text-4)' }}>
              {new Date().toLocaleDateString('en-IN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
            </p>
            <p style={{ margin: '2px 0 0', fontSize: '11px', color: 'var(--t-text-4)' }}>{done} of {total} tasks completed</p>
          </div>
        </div>

        {/* Filter tabs */}
        <div style={{ display: 'flex', gap: '0.4rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
          {FILTERS.map(f => (
            <button key={f} onClick={() => setFilter(f)} style={{
              padding: '4px 13px', borderRadius: '4px', fontSize: '12px', fontWeight: 600, cursor: 'pointer', transition: 'all 0.12s',
              border: filter === f ? '1.5px solid #f59e0b' : '1.5px solid var(--t-border)',
              background: filter === f ? '#f59e0b' : 'var(--t-bg-card)',
              color: filter === f ? '#000' : 'var(--t-text-3)',
            }}>{f}</button>
          ))}
        </div>
      </div>

      {/* Stat cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginBottom: '1.25rem' }}>
        {[
          { label: 'TOTAL TASKS', value: total,      icon: ListChecks,   accent: '#6366f1' },
          { label: 'IN PROGRESS', value: inProgress,  icon: Clock,        accent: '#d97706' },
          { label: 'COMPLETED',   value: done,         icon: CheckCircle2, accent: '#059669' },
          { label: 'OVERDUE',     value: overdue,      icon: AlertCircle,  accent: '#dc2626' },
        ].map(({ label, value, icon: Icon, accent }) => (
          <div key={label} style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderTop: `3px solid ${accent}`, borderRadius: '6px', padding: '0.9rem 1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                <p style={{ margin: 0, fontSize: '10px', fontWeight: 700, color: 'var(--t-text-4)', letterSpacing: '0.06em' }}>{label}</p>
                <p style={{ margin: '6px 0 0', fontSize: '2rem', fontWeight: 800, color: 'var(--t-text-1)', lineHeight: 1 }}>{value}</p>
              </div>
              <div style={{ width: 34, height: 34, borderRadius: '6px', background: `${accent}15`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Icon size={17} color={accent} />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Distribution bar */}
      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', padding: '1rem 1.25rem', marginBottom: '1.25rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
          <p style={{ margin: 0, fontSize: '10px', fontWeight: 700, color: 'var(--t-text-4)', letterSpacing: '0.06em', textTransform: 'uppercase', display: 'flex', alignItems: 'center', gap: 6 }}>
            <LayoutGrid size={11} /> PLAN DISTRIBUTION
          </p>
          <span style={{ fontSize: '12px', fontWeight: 700, color: '#f59e0b' }}>{pct}% complete</span>
        </div>
        <div style={{ height: 8, borderRadius: 99, background: 'var(--t-bg-sub)', overflow: 'hidden', display: 'flex' }}>
          <div style={{ width: `${done / total * 100}%`,        background: '#059669', transition: 'width 0.4s' }} />
          <div style={{ width: `${inProgress / total * 100}%`,  background: '#d97706', transition: 'width 0.4s' }} />
          <div style={{ width: `${overdue / total * 100}%`,     background: '#dc2626', transition: 'width 0.4s' }} />
        </div>
        <div style={{ display: 'flex', gap: '1.25rem', marginTop: '0.4rem' }}>
          {[['Done', '#059669', done], ['In Progress', '#d97706', inProgress], ['Overdue', '#dc2626', overdue]].map(([l, c, v]) => (
            <span key={l} style={{ display: 'flex', alignItems: 'center', gap: 5, fontSize: '11px', color: 'var(--t-text-3)' }}>
              <span style={{ width: 8, height: 8, borderRadius: 2, background: c, display: 'inline-block' }} />
              {l}: <strong style={{ color: 'var(--t-text-2)' }}>{v} units</strong>
            </span>
          ))}
        </div>
      </div>

      {/* Add task */}
      <form onSubmit={addTask} style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
        <input value={newTitle} onChange={e => setNewTitle(e.target.value)} placeholder="New task title…"
          style={{ flex: 1, background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '5px', padding: '0.5rem 0.9rem', color: 'var(--t-text-1)', fontSize: '13px', outline: 'none' }} />
        <button type="submit" style={{ display: 'flex', alignItems: 'center', gap: '5px', padding: '0.5rem 1rem', background: '#f59e0b', color: '#000', border: 'none', borderRadius: '5px', fontWeight: 700, fontSize: '12px', cursor: 'pointer' }}>
          <Plus size={14} /> Add Task
        </button>
      </form>

      {/* Task table */}
      <div style={{ background: 'var(--t-bg-card)', border: '1px solid var(--t-border)', borderRadius: '6px', overflow: 'hidden' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2rem 1fr 7rem 5rem 7rem 2.5rem', gap: '0.5rem', padding: '0.55rem 1.25rem', background: 'var(--t-bg-sub)', borderBottom: '1px solid var(--t-border)' }}>
          {['', 'Task', 'Category', 'Priority', 'Status', ''].map((h, i) => (
            <span key={i} style={{ fontSize: '10px', fontWeight: 700, color: 'var(--t-text-4)', letterSpacing: '0.07em', textTransform: 'uppercase' }}>{h}</span>
          ))}
        </div>

        {visible.length === 0 && (
          <div style={{ padding: '2.5rem', textAlign: 'center', color: 'var(--t-text-4)', fontSize: '13px' }}>No tasks found.</div>
        )}

        {visible.map((task, idx) => {
          const sm = STATUS_META[task.status];
          return (
            <div key={task.id}
              style={{ display: 'grid', gridTemplateColumns: '2rem 1fr 7rem 5rem 7rem 2.5rem', gap: '0.5rem', alignItems: 'center', padding: '0.7rem 1.25rem', borderBottom: idx < visible.length - 1 ? '1px solid var(--t-separator)' : 'none', transition: 'background 0.1s', cursor: 'default' }}
              onMouseEnter={e => e.currentTarget.style.background = 'var(--t-bg-hover)'}
              onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
            >
              <button onClick={() => toggle(task.id)} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0, display: 'flex' }}>
                {task.status === 'done' ? <CheckCircle2 size={16} color="#059669" /> : <Circle size={16} color="var(--t-border)" />}
              </button>
              <span style={{ fontSize: '13px', color: task.status === 'done' ? 'var(--t-text-4)' : 'var(--t-text-1)', textDecoration: task.status === 'done' ? 'line-through' : 'none', fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {task.title}
              </span>
              <span style={{ fontSize: '11px', color: 'var(--t-text-3)' }}>{task.category}</span>
              <span style={{ display: 'flex', alignItems: 'center', gap: 5, fontSize: '11px', color: 'var(--t-text-2)', textTransform: 'capitalize', fontWeight: 500 }}>
                <span style={{ width: 7, height: 7, borderRadius: '50%', background: PRIORITY_COLOR[task.priority], flexShrink: 0, display: 'inline-block' }} />
                {task.priority}
              </span>
              <span style={{ fontSize: '10px', fontWeight: 700, letterSpacing: '0.04em', padding: '2px 9px', borderRadius: '4px', color: sm.color, background: sm.bg, border: `1px solid ${sm.border}`, display: 'inline-block', whiteSpace: 'nowrap' }}>
                {sm.label}
              </span>
              <button onClick={() => remove(task.id)}
                style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0, display: 'flex', opacity: 0.3, transition: 'opacity 0.15s' }}
                onMouseEnter={e => e.currentTarget.style.opacity = 1}
                onMouseLeave={e => e.currentTarget.style.opacity = 0.3}>
                <Trash2 size={13} color="#dc2626" />
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
}
