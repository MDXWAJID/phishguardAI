// React import not needed with new JSX transform
// Unused icon imports removed

function MetricGrid() {
  const metrics = [
    { name: 'ACCURACY', value: 97.4, color: 'bg-accent-cyan' },
    { name: 'PRECISION', value: 95.2, color: 'bg-accent-green' },
    { name: 'RECALL', value: 93.1, color: 'bg-accent-amber' },
    { name: 'F1 SCORE', value: 94.1, color: 'bg-white text-black' },
  ];

  return (
    <section className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
      {metrics.map((m, i) => (
        <div key={i} className="card p-4">
          <p className="text-xs text-muted uppercase mb-1">{m.name}</p>
          <p className="text-3xl font-bold mb-2" id={`metric-${i}`}>{m.value}%</p>
          <div className="w-full bg-panel-bg-alt rounded h-2 overflow-hidden">
            <div className={`${m.color} h-full`} style={{ width: `${m.value}%` }}></div>
          </div>
        </div>
      ))}
    </section>
  );
}

export default MetricGrid;
