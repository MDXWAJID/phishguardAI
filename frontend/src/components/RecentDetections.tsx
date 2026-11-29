// React import not needed with new JSX transform
import { useDashboardData } from '../hooks/useDashboardData';
import { Download } from 'lucide-react';

function RecentDetections() {
  const { detections } = useDashboardData();

  const exportCsv = () => {
    const header = ['URL', 'Threat Score', 'Prediction'];
    const rows = detections.map(d => [
      d.url,
      `${d.confidence.toFixed(1)}%`,
      d.verdict,
    ].join(','));
    const csvContent = [header.join(','), ...rows].join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'recent_detections.csv');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <section className="card mb-6">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-lg font-semibold flex items-center">
          🕐 Recent Detections
        </h2>
        <button
          onClick={exportCsv}
          className="flex items-center px-3 py-1 bg-panel-bg border border-low rounded-full text-sm hover:bg-panel-bg/80"
        >
          <Download className="w-4 h-4 mr-1" /> Export CSV
        </button>
      </div>
      <div className="overflow-auto">
        <table className="w-full table-auto text-sm">
          <thead className="text-left text-xs uppercase text-muted">
            <tr>
              <th className="px-2 py-1">URL</th>
              <th className="px-2 py-1">Threat Score</th>
              <th className="px-2 py-1">Prediction</th>
            </tr>
          </thead>
          <tbody>
            {detections.map((d, i) => (
              <tr key={i} className="border-t border-low">
                <td className="px-2 py-1 font-mono break-all">{d.url}</td>
                <td className="px-2 py-1">
                  <div className="flex items-center">
                    <div className="w-24 bg-panel-bg-alt h-2 rounded overflow-hidden mr-2">
                      <div
                        className={`h-full ${d.verdict === 'PHISHING' ? 'bg-accent-red' : d.verdict === 'SUSPICIOUS' ? 'bg-accent-amber' : 'bg-accent-green'}`}
                        style={{ width: `${d.confidence}%` }}
                      ></div>
                    </div>
                    <span>{d.confidence.toFixed(1)}%</span>
                  </div>
                </td>
                <td className="px-2 py-1">
                  <span
                    className={`pill ${d.verdict === 'PHISHING' ? 'bg-accent-red text-black' : d.verdict === 'SUSPICIOUS' ? 'bg-accent-amber text-black' : 'bg-accent-green text-black'}`}
                  >
                    {d.verdict}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default RecentDetections;
