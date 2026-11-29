// React import not needed with new JSX transform
import { useState } from 'react';

export interface Detection {
  url: string;
  verdict: string;
  confidence: number;
  features: Record<string, unknown>;
}

export interface ActivityPoint {
  time: string;
  safe: number;
  suspicious: number;
  phishing: number;
}

export function useDashboardData() {
  const [stats, setStats] = useState({ totalScanned: 0, threats: 0, suspicious: 0, safe: 0 });
  const [metrics] = useState({ accuracy: 97.4, precision: 95.2, recall: 93.1, f1: 94.1 });
  const [threatLevel, setThreatLevel] = useState({ percent: 0, label: 'SAFE' });
  const [activityData, setActivityData] = useState<ActivityPoint[]>([]);
  const [detections, setDetections] = useState<Detection[]>([]);

  const analyze = async (url: string) => {
    try {
      const resp = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: url, content_type: 'url' }),
        credentials: 'include',
      });
      const data = await resp.json();
      const verdict = (data.verdict || 'safe').toLowerCase();
      const confidence = parseFloat(data.confidence) || 0;

      // Update threat level gauge
      let label = 'SAFE';
      if (verdict === 'phishing') {
        label = confidence > 70 ? 'PHISHING' : 'SUSPICIOUS';
      } else if (verdict === 'suspicious') {
        label = 'SUSPICIOUS';
      }
      setThreatLevel({ percent: confidence, label });

      // Update stats counts
      setStats(prev => ({
        totalScanned: prev.totalScanned + 1,
        threats: prev.threats + (verdict === 'phishing' ? 1 : 0),
        suspicious: prev.suspicious + (verdict === 'suspicious' ? 1 : 0),
        safe: prev.safe + (verdict === 'safe' ? 1 : 0),
      }));

      // Append to recent detections
      setDetections(d => [
        {
          url,
          verdict: label,
          confidence,
          features: data.features || {},
        },
        ...d,
      ].slice(0, 20)); // keep latest 20
    } catch (e) {
      console.error('Analyze error', e);
    }
  };

  // Mock activity data (last 24h)
  if (activityData.length === 0) {
    const now = new Date();
    const points: ActivityPoint[] = [];
    for (let i = 0; i < 12; i++) {
      points.push({
        time: new Date(now.getTime() - i * 2 * 60 * 60 * 1000).toISOString().slice(11, 16),
        safe: Math.floor(Math.random() * 4) + 1,
        suspicious: Math.floor(Math.random() * 3),
        phishing: Math.floor(Math.random() * 2),
      });
    }
    setActivityData(points.reverse());
  }

  return { stats, metrics, threatLevel, activityData, detections, analyze };
}
