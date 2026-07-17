'use client';

import React from 'react';
import { motion } from 'framer-motion';

interface ScoreCardProps {
  score: number;
  label?: string;
  title: string;
  summary?: string;
  size?: 'sm' | 'md' | 'lg';
  glow?: boolean;
}

// Reactively observe HTML dark mode changes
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

export function getScoreColor(score: number, isDark = false): {
  text: string;
  bg: string;
  stroke: string;
  glow: string;
  band: string;
} {
  if (score >= 90) {
    return {
      text: isDark ? 'text-accent' : 'text-emerald-700',
      bg: isDark ? 'bg-accent/10 border border-accent/20' : 'bg-emerald-50 border border-emerald-100',
      stroke: isDark ? '#8fa89b' : '#5a7261',
      glow: 'shadow-emerald-500/5',
      band: 'Excellent',
    };
  }
  if (score >= 75) {
    return {
      text: isDark ? 'text-info' : 'text-cyan-700',
      bg: isDark ? 'bg-info/10 border border-info/20' : 'bg-cyan-50 border border-cyan-100',
      stroke: isDark ? '#648da8' : '#486a87',
      glow: 'shadow-cyan-500/5',
      band: 'Good',
    };
  }
  if (score >= 60) {
    return {
      text: 'text-amber-700',
      bg: isDark ? 'bg-warning/10 border border-warning/20' : 'bg-amber-50 border border-amber-100',
      stroke: '#cc9b43',
      glow: 'shadow-amber-500/5',
      band: 'Needs Improvement',
    };
  }
  if (score >= 40) {
    return {
      text: 'text-orange-700',
      bg: isDark ? 'bg-orange-500/10 border border-orange-500/20' : 'bg-orange-50 border border-orange-100',
      stroke: '#cc6a3a',
      glow: 'shadow-orange-500/5',
      band: 'Poor',
    };
  }
  return {
    text: 'text-rose-700',
    bg: isDark ? 'bg-destructive/10 border border-destructive/20' : 'bg-rose-50 border border-rose-100',
    stroke: '#cc4d4d',
    glow: 'shadow-rose-500/5',
    band: 'Critical',
  };
}

export default function ScoreCard({
  score,
  label,
  title,
  summary,
  size = 'md',
  glow = true,
}: ScoreCardProps) {
  const isDark = useIsDarkMode();
  const roundedScore = Math.round(score);
  const colors = getScoreColor(roundedScore, isDark);

  // SVG Circular path details
  const radius = size === 'lg' ? 70 : size === 'md' ? 45 : 30;
  const strokeWidth = size === 'lg' ? 10 : size === 'md' ? 8 : 6;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (roundedScore / 100) * circumference;

  const bgCircleStroke = isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(17, 29, 46, 0.05)';

  return (
    <div
      className={`rounded-xl border border-border bg-card p-6 flex flex-col items-center text-center transition-all duration-300 shadow-sm hover:shadow-md ${
        size === 'lg' ? 'md:col-span-3 lg:col-span-1 p-8 glow-card-indigo' : ''
      }`}
    >
      {/* Title */}
      <h4 className={`text-muted-foreground font-medium ${size === 'lg' ? 'text-lg mb-6' : 'text-sm mb-4'}`}>
        {title}
      </h4>

      {/* Circle Container */}
      <div className="relative flex items-center justify-center mb-4 select-none">
        <svg
          width={radius * 2 + strokeWidth * 2}
          height={radius * 2 + strokeWidth * 2}
          className="transform -rotate-90"
        >
          {/* Background circle */}
          <circle
            cx={radius + strokeWidth}
            cy={radius + strokeWidth}
            r={radius}
            fill="transparent"
            stroke={bgCircleStroke}
            strokeWidth={strokeWidth}
          />
          {/* Foreground animated score circle */}
          <motion.circle
            cx={radius + strokeWidth}
            cy={radius + strokeWidth}
            r={radius}
            fill="transparent"
            stroke={colors.stroke}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1.2, ease: 'easeOut' }}
            strokeLinecap="round"
          />
        </svg>

        {/* Central Text */}
        <div className="absolute flex flex-col items-center justify-center">
          <span
            className={`font-mono font-bold text-foreground ${
              size === 'lg' ? 'text-5xl' : size === 'md' ? 'text-3xl' : 'text-xl'
            }`}
          >
            {roundedScore}
          </span>
          {size === 'lg' && (
            <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full mt-2 uppercase tracking-wide font-mono ${colors.bg} ${colors.text}`}>
              {label || colors.band}
            </span>
          )}
        </div>
      </div>

      {/* Label and Summary details for smaller/medium sizes */}
      {size !== 'lg' && (
        <div className="space-y-1">
          <div className="flex items-center justify-center gap-1.5">
            <span className={`w-1.5 h-1.5 rounded-full`} style={{ backgroundColor: colors.stroke }} />
            <span className={`text-xs font-bold font-mono tracking-wide uppercase ${colors.text}`}>
              {label || colors.band}
            </span>
          </div>
        </div>
      )}

      {summary && (
        <p className="text-xs text-muted-foreground/80 leading-relaxed mt-3 max-w-[200px] mx-auto">
          {summary}
        </p>
      )}
    </div>
  );
}
