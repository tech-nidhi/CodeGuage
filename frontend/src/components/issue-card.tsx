'use client';

import React from 'react';
import { Badge } from './ui/badge';
import {
  AlertTriangle,
  XOctagon,
  Info,
  ChevronRight
} from 'lucide-react';
import { Finding } from '@/lib/api';

interface IssueCardProps {
  finding: Finding;
  metricName: string;
  onLineClick?: (line: number) => void;
}

export default function IssueCard({ finding, metricName, onLineClick }: IssueCardProps) {
  const isError = finding.severity === 'error';
  const isWarning = finding.severity === 'warning';

  const getSeverityIcon = () => {
    if (isError) return <XOctagon className="w-4 h-4 text-rose-600 shrink-0" />;
    if (isWarning) return <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />;
    return <Info className="w-4 h-4 text-cyan-700 shrink-0" />;
  };

  const getSeverityStyles = () => {
    if (isError) return 'border-rose-200 bg-rose-50/40 hover:border-rose-400/60 shadow-sm';
    if (isWarning) return 'border-amber-200 bg-amber-50/40 hover:border-amber-400/60 shadow-sm';
    return 'border-border/80 bg-slate-50/30 hover:border-accent/40 shadow-sm';
  };

  return (
    <div
      className={`border rounded-lg p-4 transition-all duration-200 flex items-start gap-3.5 ${getSeverityStyles()}`}
    >
      {/* Icon */}
      <div className="mt-0.5">{getSeverityIcon()}</div>

      {/* Content */}
      <div className="flex-1 space-y-1 text-left">
        <div className="flex items-center gap-2 flex-wrap">
          <Badge
            variant={isError ? 'destructive' : isWarning ? 'warning' : 'info'}
            className="px-2 py-0 uppercase text-[9px] font-mono tracking-wider font-bold"
          >
            {finding.severity}
          </Badge>
          <span className="text-[10px] text-muted-foreground font-mono font-medium capitalize">
            {metricName} analyzer
          </span>
          {finding.symbol && (
            <span className="text-[10px] bg-secondary border border-border text-foreground/80 px-1.5 py-0.2 rounded font-mono">
              symbol: {finding.symbol}
            </span>
          )}
        </div>

        <p className="text-foreground/90 text-sm leading-relaxed pr-2 font-sans">
          {finding.message}
        </p>
      </div>

      {/* Navigation Line Badge */}
      {finding.line !== null && (
        <button
          onClick={() => onLineClick?.(finding.line!)}
          className="flex items-center gap-1 bg-secondary hover:bg-secondary/80 border border-border transition-all px-2.5 py-1 rounded text-[10px] font-mono text-foreground font-semibold cursor-pointer active:scale-95 group shrink-0"
        >
          <span>Line {finding.line}</span>
          <ChevronRight className="w-3 h-3 text-muted-foreground group-hover:translate-x-0.5 transition-transform" />
        </button>
      )}
    </div>
  );
}
