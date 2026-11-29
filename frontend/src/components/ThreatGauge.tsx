// Removed unused React import
import { RadialBarChart, RadialBar, Legend } from 'recharts';
import { useDashboardData } from '../hooks/useDashboardData';

function ThreatGauge() {
  const { threatLevel } = useDashboardData();

  const data = [{ name: 'Threat', value: threatLevel.percent, fill: threatLevel.label === 'PHISHING' ? '#ff4d4f' : threatLevel.label === 'SUSPICIOUS' ? '#ffbf00' : '#00ff9d' }];

  return (
    <section className="card mb-6">
      <h2 className="text-lg font-semibold mb-2">Current Threat Level</h2>
      <div className="flex justify-center">
        <RadialBarChart
          width={200}
          height={200}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={80}
          barSize={10}
          data={data}
          startAngle={180}
          endAngle={0}
        >
          <RadialBar label={{ position: 'insideStart', fill: '#fff' }} background dataKey="value" />
          <Legend />
        </RadialBarChart>
      </div>
      <p className="text-center text-xl font-bold mt-2" id="threat-label">{threatLevel.label}</p>
    </section>
  );
}

export default ThreatGauge;
