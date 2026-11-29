// React import not needed with new JSX transform
import { BarChart3, Shield, AlertTriangle, CheckCircle } from 'lucide-react';

function StatGrid() {
  const stats = [
    { label: 'TOTAL SCANNED', value: 0, icon: <BarChart3 className="w-5 h-5" />, color: 'text-accent-cyan' },
    { label: 'THREATS BLOCKED', value: 0, icon: <Shield className="w-5 h-5" />, color: 'text-accent-red' },
    { label: 'SUSPICIOUS', value: 0, icon: <AlertTriangle className="w-5 h-5" />, color: 'text-accent-amber' },
    { label: 'SAFE URLs', value: 0, icon: <CheckCircle className="w-5 h-5" />, color: 'text-accent-green' },
  ];

  return (
    <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      {stats.map((s, i) => (
        <div key={i} className="card flex items-center space-x-3">
          <div className={s.color}>{s.icon}</div>
          <div>
            <p className="text-xs text-muted mb-1">{s.label}</p>
            <p className="text-xl font-semibold" id={`stat-${i}`}>{s.value}</p>
          </div>
        </div>
      ))}
    </section>
  );
}

export default StatGrid;
