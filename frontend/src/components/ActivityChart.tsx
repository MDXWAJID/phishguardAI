// React import not needed with new JSX transform
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from 'recharts';
import { useDashboardData } from '../hooks/useDashboardData';

function ActivityChart() {
  const { activityData } = useDashboardData();

  return (
    <section className="card mb-6">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-lg font-semibold">📈 24h Activity Timeline</h2>
        {/* Legend */}
        <div className="flex space-x-4 text-sm">
          <span className="flex items-center"><span className="w-3 h-3 mr-1 bg-accent-green rounded-full"></span> Safe</span>
          <span className="flex items-center"><span className="w-3 h-3 mr-1 bg-accent-amber rounded-full"></span> Suspicious</span>
          <span className="flex items-center"><span className="w-3 h-3 mr-1 bg-accent-red rounded-full"></span> Phishing</span>
        </div>
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={activityData}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border-low)" />
          <XAxis dataKey="time" stroke="var(--text-muted)" />
          <YAxis allowDecimals={false} stroke="var(--text-muted)" />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="safe" stroke="var(--accent-green)" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="suspicious" stroke="var(--accent-amber)" strokeWidth={2} dot={false} />
          <Line type="monotone" dataKey="phishing" stroke="var(--accent-red)" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </section>
  );
}

export default ActivityChart;
