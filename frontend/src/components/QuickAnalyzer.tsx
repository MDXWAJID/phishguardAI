// React import not needed with new JSX transform
import { useState } from 'react';
import { Search, Shield } from 'lucide-react';
import { useDashboardData } from '../hooks/useDashboardData';

function QuickAnalyzer() {
  const [url, setUrl] = useState('');
  const { analyze } = useDashboardData();

  const handleAnalyze = async () => {
    if (!url.trim()) return;
    await analyze(url);
    setUrl('');
  };

  const quickTests = [
    { label: 'Safe URL', value: 'https://example.com' },
    { label: 'Suspicious', value: 'http://phishy.xyz/login' },
    { label: 'Phishing 🚨', value: 'http://malicious.tld/secure' },
    { label: 'IP Phish', value: 'http://123.45.67.89/login' },
  ];

  return (
    <section className="card mb-6">
      <h2 className="text-lg font-semibold mb-2 flex items-center">
        <Search className="w-5 h-5 mr-2 text-accent-cyan" />
        Quick URL Analyzer
      </h2>
      <p className="text-sm text-muted mb-4">Browser‑style address bar with real‑time threat detection</p>
      <div className="flex space-x-2 mb-4">
        <input
          type="text"
          placeholder="Enter URL to analyze..."
          value={url}
          onChange={e => setUrl(e.target.value)}
          className="flex-1 px-3 py-2 bg-panel-bg border border-low rounded-lg focus:outline-none focus:ring-1 focus:ring-accent-cyan"
        />
        <button
          onClick={handleAnalyze}
          className="flex items-center px-4 py-2 bg-accent-cyan text-black rounded-lg hover:bg-accent-cyan/80 transition"
        >
          <Search className="w-4 h-4 mr-1" /> Analyze
        </button>
        <button className="flex items-center px-3 py-2 bg-panel-bg border border-low rounded-lg hover:bg-panel-bg/80">
          <Shield className="w-4 h-4" />
        </button>
      </div>
      <div className="flex space-x-2">
        {quickTests.map(test => (
          <button
            key={test.label}
            onClick={() => analyze(test.value)}
            className="px-3 py-1 bg-panel-bg border border-low rounded-full text-sm hover:bg-panel-bg/80"
          >
            {test.label}
          </button>
        ))}
      </div>
    </section>
  );
}

export default QuickAnalyzer;
