'use client';

import React, { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { getScoreColor } from './score-card';
import {
  Code,
  FileCode,
  Gauge,
  Layers,
  HelpCircle,
  Minimize2,
  FileSpreadsheet,
  ChevronDown,
  ChevronUp
} from 'lucide-react';

interface MetricCardProps {
  name: string;
  score: number;
  rawValues: Record<string, any>;
  findingsCount: number;
  weight: number;
}

const METRIC_DETAILS: Record<
  string,
  { label: string; description: string; icon: any }
> = {
  complexity: {
    label: 'Cyclomatic Complexity',
    description: 'Measures independent execution paths through functions.',
    icon: Gauge,
  },
  naming: {
    label: 'Function & Variable Naming',
    description: 'Evaluates style and descriptiveness of identifiers.',
    icon: Code,
  },
  functions: {
    label: 'Function Length & Size',
    description: 'Analyzes parameters, lines of code, and returns per function.',
    icon: FileCode,
  },
  nesting: {
    label: 'Nesting Depth',
    description: 'Detects deep loop/conditional structures (mental load).',
    icon: Layers,
  },
  edge_cases: {
    label: 'Edge Case Readiness',
    description: 'Checks for None/null checks and robust input guard clauses.',
    icon: HelpCircle,
  },
  duplication: {
    label: 'Code Duplication',
    description: 'Scans for copy-paste AST trees and duplicate code structures.',
    icon: Minimize2,
  },
  cohesion: {
    label: 'Module Cohesion (LCOM)',
    description: 'Measures how tightly related the methods of a class are.',
    icon: FileSpreadsheet,
  },
};

function getKeyInsight(name: string, score: number, rawValues: Record<string, any>): string {
  if (score >= 90) {
    switch (name) {
      case 'complexity':
        return 'Functions have low cyclomatic complexity, making control flow easy to follow.';
      case 'nesting':
        return 'Control flow structures are flat, minimizing cognitive parsing overhead.';
      case 'naming':
        return 'Identifiers conform to conventions and are highly descriptive.';
      case 'functions':
        return 'Functions are compact, maintain focused scope, and use minimal parameters.';
      case 'edge_cases':
        return 'Defensive practices like exception handling and guard clauses are consistently applied.';
      case 'duplication':
        return 'Code duplication is absent, indicating a reusable modular structure.';
      case 'cohesion':
        return 'Class methods show strong cohesion, sharing access to instance variables.';
      default:
        return 'All metrics for this analyzer are within optimal parameters.';
    }
  } else if (score >= 70) {
    switch (name) {
      case 'complexity':
        const maxCc = rawValues.max_cyclomatic || 0;
        return `Complexity is moderate, but function complexity peaks at ${maxCc}.`;
      case 'nesting':
        const maxNesting = rawValues.max_nesting_depth || 0;
        return `Logical nesting depth peaks at ${maxNesting}; consider simplifying deep branches.`;
      case 'naming':
        const violationsCount = rawValues.violations || 0;
        return `${violationsCount} naming style or length warning(s) were flagged in this scope.`;
      case 'functions':
        return 'Functions are mostly well-sized, with minor parameter or line length warnings.';
      case 'edge_cases':
        return 'Defensive structures exist, but check for default mutable arguments or bare except blocks.';
      case 'duplication':
        return 'Identical or highly similar code segments exist. Extracting helpers is recommended.';
      case 'cohesion':
        return 'Class attributes are moderately shared among methods; cohesion is acceptable.';
      default:
        return 'Minor issues found. Code quality is solid but has optimization potential.';
    }
  } else {
    switch (name) {
      case 'complexity':
        return 'High cyclomatic complexity detected. Decompose branch-heavy functions into smaller subroutines.';
      case 'nesting':
        return 'Deep indentation levels detected. Use early returns (guards) to flatten conditional chains.';
      case 'naming':
        return 'Multiple style violations or ambiguous variable names were flagged. Standardize identifiers.';
      case 'functions':
        return 'Overly large functions or excessive argument lists are present. Restructure long functions.';
      case 'edge_cases':
        return 'Unsafe operations or missing none-checks detected. Add defensive guard clauses.';
      case 'duplication':
        return 'Significant code redundancy found. Extract duplicate AST nodes to common helper utilities.';
      case 'cohesion':
        return 'Low class cohesion detected. Methods operate independently; split class responsibilities.';
      default:
        return 'Quality concerns flagged. Review guidelines to align code structure with standards.';
    }
  }
}

export default function MetricCard({
  name,
  score,
  rawValues,
  findingsCount,
  weight,
}: MetricCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const roundedScore = Math.round(score);
  const colors = getScoreColor(roundedScore);
  const detail = METRIC_DETAILS[name] || {
    label: name,
    description: 'Analyzer metric details',
    icon: Code,
  };
  const Icon = detail.icon;
  const insight = getKeyInsight(name, roundedScore, rawValues);

  // Helper to parse key names into readable text
  const formatKey = (key: string) => {
    return key
      .split('_')
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  const renderTelemetryValue = (key: string, val: any) => {
    // If it's a nested array/object, parse it into lists/tables
    if (key === 'per_function' && Array.isArray(val)) {
      if (val.length === 0) return <span className="text-slate-400 italic font-sans">No functions found</span>;
      return (
        <div className="mt-1.5 space-y-1 bg-secondary/40 p-2.5 rounded border border-border/60">
          <div className="text-[10px] text-slate-500 font-bold uppercase tracking-wider mb-1 font-sans">
            Function Complexity
          </div>
          <table className="w-full text-[11px] font-mono text-slate-700">
            <thead>
              <tr className="border-b border-border/20 text-slate-400 text-[10px] text-left font-sans">
                <th className="pb-1 font-medium">Function</th>
                <th className="pb-1 font-medium text-center">Line</th>
                <th className="pb-1 font-medium text-right">Complexity</th>
              </tr>
            </thead>
            <tbody>
              {val.map((f: any, idx: number) => (
                <tr key={idx} className="border-b border-border/10 last:border-0">
                  <td className="py-1 font-semibold text-slate-800 truncate max-w-[100px]">{f.name}()</td>
                  <td className="py-1 text-center text-slate-500">{f.line}</td>
                  <td className={`py-1 text-right font-bold ${f.complexity > 6 ? 'text-amber-600' : 'text-slate-600'}`}>
                    {f.complexity}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    }

    if (key === 'clones' && Array.isArray(val)) {
      if (val.length === 0) return <span className="text-slate-400 italic font-sans">No duplicates found</span>;
      return (
        <div className="mt-1.5 space-y-1.5 bg-secondary/40 p-2.5 rounded border border-border/60">
          <div className="text-[10px] text-slate-500 font-bold uppercase tracking-wider mb-1 font-sans">
            Cloned Structures
          </div>
          <div className="space-y-1 max-h-[120px] overflow-y-auto pr-1">
            {val.map((c: any, idx: number) => (
              <div key={idx} className="text-[11px] font-mono text-slate-700 bg-white p-1.5 rounded border border-border/80">
                <div className="flex justify-between text-[10px] text-accent font-bold mb-1 font-sans">
                  <span>Match #{idx + 1}</span>
                  <span>{Math.round(c.similarity * 100)}% Match</span>
                </div>
                <div className="text-slate-500 text-[10px] leading-relaxed">
                  • <span className="text-slate-800">{c.func_a}</span> (Line {c.line_a})
                </div>
                <div className="text-slate-500 text-[10px] leading-relaxed">
                  • <span className="text-slate-800">{c.func_b}</span> (Line {c.line_b})
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }

    if (key === 'signals' && typeof val === 'object' && val !== null) {
      const entries = Object.entries(val);
      if (entries.length === 0) return <span className="text-slate-400 italic font-sans">No class metrics found</span>;
      return (
        <div className="mt-1.5 space-y-1 bg-secondary/40 p-2.5 rounded border border-border/60">
          <div className="text-[10px] text-slate-500 font-bold uppercase tracking-wider mb-1 font-sans">
            Class Cohesion (LCOM)
          </div>
          <table className="w-full text-[11px] font-mono text-slate-700">
            <thead>
              <tr className="border-b border-border/20 text-slate-400 text-[10px] text-left font-sans">
                <th className="pb-1 font-medium">Class</th>
                <th className="pb-1 font-medium text-right">LCOM Score</th>
              </tr>
            </thead>
            <tbody>
              {entries.map(([cname, scoreVal]: any, idx: number) => (
                <tr key={idx} className="border-b border-border/10 last:border-0">
                  <td className="py-1 font-semibold text-slate-800 truncate max-w-[120px]">{cname}</td>
                  <td className="py-1 text-right text-slate-600 font-bold">{scoreVal}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    }

    if (typeof val === 'boolean') return val ? 'True' : 'False';
    if (typeof val === 'number') {
      if (val % 1 !== 0) return val.toFixed(2);
      return val.toString();
    }
    if (typeof val === 'object' && val !== null) {
      return (
        <ul className="list-disc list-inside space-y-0.5 pl-1 font-sans">
          {Object.entries(val).map(([subK, subV]) => (
            <li key={subK}>
              <span className="text-slate-500 font-mono">{formatKey(subK)}:</span> {String(subV)}
            </li>
          ))}
        </ul>
      );
    }
    return String(val);
  };

  return (
    <div
      className={`relative flex flex-col justify-between border border-border/80 bg-card hover:bg-secondary/40 hover:border-accent/40 rounded-xl transition-all duration-300 shadow-sm hover:shadow-slate-200/50 group p-5 ${
        isExpanded ? 'h-auto' : 'h-[235px]'
      }`}
    >
      <div className="flex flex-col h-full justify-between">
        {/* Top half */}
        <div className="space-y-3">
          {/* Header */}
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-accent/10 rounded-lg border border-accent/20 text-accent">
                <Icon className="w-4 h-4" />
              </div>
              <h4 className="text-sm font-semibold text-foreground font-sans tracking-tight">
                {detail.label}
              </h4>
            </div>
            
            <div className="flex items-center gap-2">
              <span className={`text-xl font-mono font-bold ${colors.text}`}>{roundedScore}</span>
              <Badge variant="outline" className={`px-2 py-0.5 text-[9px] font-semibold border-current/20 bg-card uppercase font-mono select-none tracking-wide ${colors.text}`}>
                {colors.band}
              </Badge>
            </div>
          </div>

          {/* Short description */}
          <p className="text-xs text-slate-600 leading-relaxed line-clamp-2 h-8 select-none font-sans">
            {detail.description}
          </p>

          {/* Key insight */}
          <div className="pl-2 border-l-2 border-accent/30 text-[11px] text-foreground/80 italic line-clamp-2 h-8 font-sans">
            {insight}
          </div>
        </div>

        {/* Expandable Technical Details Section */}
        <div className="mt-4 pt-3 border-t border-border/30 flex flex-col justify-end">
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="flex items-center justify-between w-full text-xs text-muted-foreground hover:text-foreground transition-colors font-mono font-medium cursor-pointer"
          >
            <span>Technical Details</span>
            {isExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>

          {isExpanded && (
            <div className="mt-3 pt-3 border-t border-border/20 space-y-3 text-xs">
              <div className="bg-secondary/45 rounded-lg p-3 border border-border/70 space-y-2">
                <div className="text-[9px] font-bold text-slate-400 uppercase tracking-wider font-mono">
                  Advanced Telemetry
                </div>
                
                {/* Clean parsed table */}
                <table className="w-full text-[11px] font-mono">
                  <tbody>
                    <tr className="border-b border-border/10">
                      <td className="py-1 text-slate-500">Metric Weight</td>
                      <td className="py-1 text-right text-foreground font-semibold">{Math.round(weight * 100)}%</td>
                    </tr>
                    {Object.entries(rawValues)
                      .filter(([k]) => k !== 'per_function' && k !== 'clones' && k !== 'signals')
                      .map(([k, v]) => (
                        <tr key={k} className="border-b border-border/10 last:border-0">
                          <td className="py-1 text-slate-500">{formatKey(k)}</td>
                          <td className="py-1 text-right text-foreground font-semibold">{renderTelemetryValue(k, v)}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>

                {/* Structured details if any */}
                {(rawValues.per_function || rawValues.clones || rawValues.signals) && (
                  <div className="pt-2 border-t border-border/10">
                    {rawValues.per_function && renderTelemetryValue('per_function', rawValues.per_function)}
                    {rawValues.clones && renderTelemetryValue('clones', rawValues.clones)}
                    {rawValues.signals && renderTelemetryValue('signals', rawValues.signals)}
                  </div>
                )}
              </div>

              {/* Status band and findings link */}
              <div className="flex justify-between items-center text-[10px] font-mono">
                <span className="text-muted-foreground font-medium">Analyzer State</span>
                <span className="text-foreground capitalize font-semibold">Healthy ({findingsCount} findings)</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
