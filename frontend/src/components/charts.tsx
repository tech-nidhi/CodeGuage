'use client';

import React from 'react';
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  AreaChart,
  Area
} from 'recharts';

interface DimensionData {
  name: string;
  score: number;
}

interface AnalyzerScoreData {
  name: string;
  score: number;
}

// Reactively observe HTML dark mode changes for Recharts redraws
function useIsDarkMode() {
  const [isDark, setIsDark] = React.useState(false);
  React.useEffect(() => {
    if (typeof window === 'undefined') return;
    const observer = new MutationObserver(() => {
      setIsDark(document.documentElement.classList.contains('dark'));
    });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    setIsDark(document.documentElement.classList.contains('dark'));
    return () => observer.disconnect();
  }, []);
  return isDark;
}

// Custom Tooltip component for CodeGauge theme integration
const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-card border border-border p-3 rounded-lg shadow-xl font-mono text-xs text-foreground/80">
        <p className="font-semibold text-foreground mb-1">{label}</p>
        {payload.map((item: any) => (
          <p key={item.name} style={{ color: '#5a7261' }}>
            Score: <span className="font-bold">{item.value}</span>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

// 1. Radar Chart: Compare Readability, Maintainability, Complexity
export function DimensionRadarChart({ radarData }: { radarData: DimensionData[] }) {
  const isDark = useIsDarkMode();
  const formattedData = radarData.map(d => ({
    subject: d.name.charAt(0).toUpperCase() + d.name.slice(1),
    Score: Math.round(d.score),
  }));

  const gridColor = isDark ? '#222940' : '#e2dfd5';
  const tickColor = isDark ? '#94a3b8' : '#5e6b7d';
  const accentColor = isDark ? '#8fa89b' : '#5a7261';
  const glowColor = isDark ? '#8fa89b' : '#5a7261';

  return (
    <div className="w-full h-[300px]">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart cx="50%" cy="50%" outerRadius="70%" data={formattedData}>
          <defs>
            <radialGradient id="radarGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={glowColor} stopOpacity={0.4} />
              <stop offset="100%" stopColor={accentColor} stopOpacity={0.05} />
            </radialGradient>
          </defs>
          <PolarGrid stroke={gridColor} />
          <PolarAngleAxis
            dataKey="subject"
            tick={{ fill: tickColor, fontSize: 11, fontFamily: 'var(--font-sans)', fontWeight: 500 }}
          />
          <PolarRadiusAxis
            angle={30}
            domain={[0, 100]}
            tick={{ fill: tickColor, fontSize: 10 }}
            stroke={gridColor}
          />
          <Radar
            name="Quality"
            dataKey="Score"
            stroke={accentColor}
            fill="url(#radarGlow)"
            fillOpacity={0.6}
          />
          <Tooltip content={<CustomTooltip />} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}

// 2. Bar Chart: Individual Analyzer Scores
export function AnalyzerBarChart({ barData }: { barData: AnalyzerScoreData[] }) {
  const isDark = useIsDarkMode();
  const formattedData = barData.map(d => ({
    name: d.name
      .split('_')
      .map(w => w.charAt(0).toUpperCase() + w.slice(1))
      .join(' '),
    Score: Math.round(d.score),
  }));

  const gridColor = isDark ? '#222940' : '#e2dfd5';
  const tickColor = isDark ? '#94a3b8' : '#5e6b7d';
  const accentColor = isDark ? '#8fa89b' : '#5a7261';
  const fadeColor = isDark ? '#5a7261' : '#8fa89b';

  return (
    <div className="w-full h-[300px]">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={formattedData}
          margin={{ top: 20, right: 10, left: -20, bottom: 5 }}
        >
          <defs>
            <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={accentColor} stopOpacity={1} />
              <stop offset="100%" stopColor={fadeColor} stopOpacity={0.3} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke={gridColor} vertical={false} />
          <XAxis
            dataKey="name"
            tick={{ fill: tickColor, fontSize: 10 }}
            stroke={gridColor}
            axisLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: tickColor, fontSize: 10 }}
            stroke={gridColor}
            axisLine={false}
          />
          <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(143, 168, 155, 0.04)' }} />
          <Bar
            dataKey="Score"
            fill="url(#barGradient)"
            radius={[4, 4, 0, 0]}
            maxBarSize={40}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

// 3. Trend Chart: Placeholder for future historical analytics
export function HistoricalTrendChart() {
  const isDark = useIsDarkMode();
  const simulatedHistory = [
    { name: 'Sub #1', score: 58 },
    { name: 'Sub #2', score: 62 },
    { name: 'Sub #3', score: 60 },
    { name: 'Sub #4', score: 71 },
    { name: 'Sub #5', score: 70 },
    { name: 'Sub #6', score: 79 },
    { name: 'Sub #7', score: 82 },
  ];

  const gridColor = isDark ? '#222940' : '#e2dfd5';
  const tickColor = isDark ? '#94a3b8' : '#5e6b7d';
  const accentColor = isDark ? '#8fa89b' : '#5a7261';

  return (
    <div className="w-full h-[300px]">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart
          data={simulatedHistory}
          margin={{ top: 20, right: 20, left: -20, bottom: 5 }}
        >
          <defs>
            <linearGradient id="trendGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={accentColor} stopOpacity={0.3} />
              <stop offset="100%" stopColor={accentColor} stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke={gridColor} vertical={false} />
          <XAxis
            dataKey="name"
            tick={{ fill: tickColor, fontSize: 10 }}
            stroke={gridColor}
            axisLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: tickColor, fontSize: 10 }}
            stroke={gridColor}
            axisLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          <Area
            type="monotone"
            dataKey="score"
            name="Overall Quality"
            stroke={accentColor}
            strokeWidth={2}
            fillOpacity={1}
            fill="url(#trendGradient)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
