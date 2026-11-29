// src/pages/Dashboard.tsx
// React import not needed with new JSX transform
import QuickAnalyzer from '../components/QuickAnalyzer';
import StatGrid from '../components/StatGrid';
import MetricGrid from '../components/MetricGrid';
import ThreatGauge from '../components/ThreatGauge';
import ActivityChart from '../components/ActivityChart';
import RecentDetections from '../components/RecentDetections';

function Dashboard() {
  return (
    <main className="p-6 overflow-auto">
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <section className="col-span-2">
          <QuickAnalyzer />
        </section>
        <StatGrid />
        <MetricGrid />
        <ThreatGauge />
        <section className="col-span-2">
          <ActivityChart />
        </section>
        <section className="col-span-2">
          <RecentDetections />
        </section>
      </div>
    </main>
  );
}

export default Dashboard;
