'use client';

import React, { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import {
  ArrowLeft,
  FileCode,
  AlertTriangle,
  AlertOctagon,
  TrendingUp,
  Sparkles,
  BarChart,
  HelpCircle,
  Activity,
  History,
  Code,
  Edit2
} from 'lucide-react';
import { useSubmission, useRecentSubmissions } from '@/hooks/use-submissions';
import ScoreCard, { getScoreColor } from '@/components/score-card';
import MetricCard from '@/components/metric-card';
import IssueCard from '@/components/issue-card';
import CodeEditor from '@/components/code-editor';
import { RenameModal } from '@/components/common/rename-modal';
import { AICoach } from '@/components/ai-coach';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import {
  DimensionRadarChart,
  AnalyzerBarChart,
  HistoricalTrendChart
} from '@/components/charts';

// High-Fidelity Static Mock Data for the Sample Page
const MOCK_SAMPLE_REPORT = {
  submission_id: 'sample',
  display_name: 'Binary Search Tree',
  filename: 'workspace.java',
  overall_score: 82.0,
  parse_success: true,
  parse_error: null,
  analyzer_version: '1.0.0',
  analyzed_at: new Date().toISOString(),
  metrics: [
    {
      metric_name: 'complexity',
      score: 70.0,
      raw_values: { average_complexity: 6.0, max_complexity: 11, functions_checked: 1 },
      findings: [
        {
          type: 'high_complexity',
          severity: 'warning',
          message: "Function 'process' has cyclomatic complexity of 11. Consider splitting it into smaller helper functions.",
          line: 1,
          symbol: 'process',
        },
      ],
    },
    {
      metric_name: 'naming',
      score: 78.0,
      raw_values: { total_names_checked: 12, violations: 2, violation_rate: 0.167 },
      findings: [
        {
          type: 'non_snake_case_variable',
          severity: 'warning',
          message: "Variable 'temp_odd' should use snake_case naming conventions.",
          line: 16,
          symbol: 'temp_odd',
        },
        {
          type: 'single_char_variable',
          severity: 'info',
          message: "Variable 'd' is a single-character identifier. Use a descriptive name like 'processed_items'.",
          line: 3,
          symbol: 'd',
        },
      ],
    },
    {
      metric_name: 'functions',
      score: 85.0,
      raw_values: { max_function_lines: 21, total_functions: 1, max_parameters: 1 },
      findings: [],
    },
    {
      metric_name: 'nesting',
      score: 60.0,
      raw_values: { max_nesting_depth: 4, nesting_violations: 1 },
      findings: [
        {
          type: 'excessive_nesting',
          severity: 'warning',
          message: "Nesting depth of 4 reached. Restructure conditional loops to reduce cognitive indent depth.",
          line: 11,
          symbol: 'process',
        },
      ],
    },
    {
      metric_name: 'edge_cases',
      score: 90.0,
      raw_values: { guards_detected: 1, none_checks: 1 },
      findings: [],
    },
    {
      metric_name: 'duplication',
      score: 100.0,
      raw_values: { duplicated_lines: 0, clones_found: 0 },
      findings: [],
    },
    {
      metric_name: 'cohesion',
      score: 95.0,
      raw_values: { lcom_score: 0.0, classes_checked: 0 },
      findings: [],
    },
  ],
  quality_report: {
    dimensions: {
      readability: {
        name: 'readability',
        score: 81.0,
        label: 'Good',
        summary: 'Readability is solid, though variable naming conventions and line formatting present optimization space.',
        contributing_metrics: { naming: 78.0, nesting: 60.0, functions: 85.0 },
        metric_weights: { naming: 0.5, nesting: 0.3, functions: 0.2 },
        top_issues: [],
      },
      maintainability: {
        name: 'maintainability',
        score: 84.0,
        label: 'Good',
        summary: 'Excellent maintainability rating. Absence of code duplication prevents logic fragmentation.',
        contributing_metrics: { duplication: 100.0, cohesion: 95.0, functions: 85.0, edge_cases: 90.0 },
        metric_weights: { duplication: 0.3, cohesion: 0.25, functions: 0.25, edge_cases: 0.2 },
        top_issues: [],
      },
      complexity: {
        name: 'complexity',
        score: 72.0,
        label: 'Good',
        summary: 'Cognitive load is moderate but deep loop indentation flags complex structural branches.',
        contributing_metrics: { complexity: 70.0, nesting: 60.0 },
        metric_weights: { complexity: 0.65, nesting: 0.35 },
        top_issues: ['Reduce nesting depths within process() line 11'],
      },
      overall_quality: {
        name: 'overall_quality',
        score: 82.0,
        label: 'Good',
        summary: 'The code meets standard quality levels. Addressing naming warnings and flattening structures is suggested.',
        contributing_metrics: { readability: 81.0, maintainability: 84.0, complexity: 72.0 },
        metric_weights: { readability: 0.35, maintainability: 0.35, complexity: 0.3 },
        top_issues: [],
      },
    },
  },
};

const MOCK_SAMPLE_CODE = `def process(x):
    # Bad name, nested structures, generic values
    d = []
    for i in range(len(x)):
        val = x[i]
        if val is not None:
            if len(val) > 0:
                for j in range(len(val)):
                    item = val[j]
                    if item > 10:
                        # Deep nesting depth (Level 4)
                        if item % 2 == 0:
                            temp = item * 2
                            d.append(temp)
                        else:
                            temp_odd = item + 5
                            d.append(temp_odd)
    # Average cohesion and naming violations
    return d
`;

export default function ReportPage() {
  const params = useParams();
  const router = useRouter();
  const { history } = useRecentSubmissions();
  const [highlightLine, setHighlightLine] = useState<number | null>(null);

  const submissionId = params.id as string;
  const isSample = submissionId === 'sample';

  // Retrieve code from local storage
  const [cachedCode, setCachedCode] = useState<string>('');
  useEffect(() => {
    if (isSample) {
      setCachedCode(MOCK_SAMPLE_CODE);
    } else if (typeof window !== 'undefined') {
      const matched = history.find((h) => h.id === submissionId);
      if (matched?.fullCode) {
        setCachedCode(matched.fullCode);
      }
    }
  }, [submissionId, history, isSample]);

  // Query live backend results (skipped if sample mode is active)
  const { submission, results: liveResults, isLoading, isError, error } = useSubmission(
    isSample ? undefined : submissionId
  );

  const results = isSample ? MOCK_SAMPLE_REPORT : liveResults;

  const [customDisplayName, setCustomDisplayName] = useState<string | null>(null);
  const [isRenameOpen, setIsRenameOpen] = useState(false);
  const [activeRightTab, setActiveRightTab] = useState<'telemetry' | 'ai-coach'>('telemetry');

  useEffect(() => {
    if (results?.display_name) {
      setCustomDisplayName(results.display_name);
    }
  }, [results]);

  const getReportName = () => {
    if (isSample) return 'Binary Search Tree';
    if (customDisplayName) return customDisplayName;
    if (results?.display_name) return results.display_name;
    
    if (cachedCode) {
      const classMatch = cachedCode.match(/\bclass\s+([a-zA-Z_][a-zA-Z0-9_]*)/);
      if (classMatch) return classMatch[1];
      
      const lang = submission?.language || 'python';
      if (lang === 'python') {
        const defMatch = cachedCode.match(/\bdef\s+([a-zA-Z_][a-zA-Z0-9_]*)/);
        if (defMatch) return defMatch[1];
      } else {
        const funcMatch = cachedCode.match(/\b[a-zA-Z_][a-zA-Z0-9_<>\s]*\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^)]*\)\s*\{/);
        if (funcMatch) return funcMatch[1];
      }
    }
    const capLang = (submission?.language || 'python').charAt(0).toUpperCase() + (submission?.language || 'python').slice(1);
    return `${capLang} Submission`;
  };

  const handleRenameSuccess = (newName: string) => {
    setCustomDisplayName(newName);
  };

  // Click line number triggers monaco scrolling
  const handleLineClick = (line: number) => {
    setHighlightLine(line);
  };

  if (isLoading) {
    return (
      <div className="flex-1 p-6 md:p-8 space-y-6">
        <div className="flex items-center gap-4">
          <Skeleton className="h-9 w-24" />
          <Skeleton className="h-7 w-48" />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Skeleton className="h-[250px] lg:col-span-1" />
          <Skeleton className="h-[250px] lg:col-span-2" />
        </div>
        <Skeleton className="h-[400px] w-full" />
      </div>
    );
  }

  // Handle Backend offline/invalid id query fail
  if (isError || !results) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-8 space-y-4 text-center">
        <AlertTriangle className="w-12 h-12 text-destructive" />
        <h3 className="text-xl font-bold text-foreground">No Analysis Found</h3>
        <p className="text-muted-foreground text-xs max-w-md">
          {error?.message ||
            'We were unable to retrieve the report. Please make sure the backend server is reachable.'}
        </p>
        <div className="flex gap-3 pt-2">
          <Button variant="outline" onClick={() => router.push('/analyze')}>
            <ArrowLeft className="w-4 h-4 mr-2" /> Back to Workspace
          </Button>
        </div>
      </div>
    );
  }

  // Handle AST Compiler Parse Failures (e.g. Syntax Errors)
  if (!results.parse_success) {
    return (
      <div className="flex-1 p-6 md:p-8 space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" onClick={() => router.push('/analyze')}>
            <ArrowLeft className="w-4 h-4 mr-1.5" /> Back
          </Button>
          <span className="text-sm text-muted-foreground font-mono">Submission {submissionId.slice(0, 8)}</span>
        </div>

        <div className="bg-rose-50 border border-rose-200 rounded-xl p-6 md:p-8 space-y-4 max-w-4xl mx-auto text-left">
          <div className="flex items-center gap-3 text-rose-600">
            <AlertOctagon className="w-8 h-8" />
            <h2 className="text-lg font-bold">
              {(submission?.language || 'python').charAt(0).toUpperCase() + (submission?.language || 'python').slice(1)} Compilation/Syntax Error
            </h2>
          </div>
          <p className="text-xs text-muted-foreground leading-relaxed">
            The AST analyzer could not parse your {(submission?.language || 'python')} code. Make sure your script runs and is free of syntax errors.
          </p>

          <div className="bg-slate-950 rounded-lg p-4 border border-border font-mono text-xs text-rose-400 select-all overflow-x-auto">
            {results.parse_error || 'SyntaxError: unexpected EOF while parsing'}
          </div>

          <div className="border-t border-border/60 pt-4 space-y-2">
            <h4 className="text-xs font-semibold text-foreground">Tips for resolution:</h4>
            <ul className="list-disc list-inside text-xs text-muted-foreground space-y-1.5 font-mono">
              <li>Check missing parentheses, brackets, or key structures.</li>
              <li>Verify code syntax matches {(submission?.language || 'python')} formatting.</li>
              <li>Load the workspace template to check how clean code is structured.</li>
            </ul>
          </div>
        </div>
      </div>
    );
  }

  // core dimension values
  const qualityReport = results.quality_report;
  const dimensions = (qualityReport?.dimensions || {}) as Record<string, any>;
  const overall = dimensions.overall_quality || { score: 0, label: 'Unknown', summary: 'No details' };
  const readability = dimensions.readability || { score: 0 };
  const maintainability = dimensions.maintainability || { score: 0 };
  const complexity = dimensions.complexity || { score: 0 };

  // Prepare radar values
  const radarChartData = [
    { name: 'Readability', score: readability.score },
    { name: 'Maintainability', score: maintainability.score },
    { name: 'Complexity', score: complexity.score },
  ];

  // Prepare bar values (all 7 analyzers)
  const barChartData = results.metrics.map((m) => ({
    name: m.metric_name,
    score: m.score,
  }));

  // Extract all findings
  const allFindings = results.metrics.flatMap((m) =>
    m.findings.map((f) => ({
      ...f,
      severity: f.severity as 'info' | 'warning' | 'error',
      metricName: m.metric_name,
    }))
  );

  const strengths = allFindings.filter((f) => f.severity === 'info');
  const criticalIssues = allFindings.filter((f) => f.severity === 'error' || f.severity === 'warning');

  return (
    <div className="flex-1 flex flex-col p-6 md:p-8 space-y-6">
      {/* Top action header */}
      <div className="flex items-center justify-between border-b border-border/40 pb-4 shrink-0">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" onClick={() => router.push('/analyze')} className="text-muted-foreground">
            <ArrowLeft className="w-4 h-4 mr-1.5" /> Back to workspace
          </Button>
          <span className="text-border">|</span>
          <span className="text-xs text-muted-foreground font-mono select-all">
            SUBMISSION ID: {submissionId}
          </span>
          <span className="text-border">|</span>
          <Badge variant="outline" className="px-2 py-0 text-[10px] font-mono capitalize text-accent bg-accent/5 border-accent/25">
            Language: {submission?.language || 'python'}
          </Badge>
          {isSample && (
            <Badge variant="default" className="bg-accent/15 text-accent border border-accent/25 uppercase font-mono">
              Sample mode
            </Badge>
          )}
        </div>
        <div className="text-[10px] text-muted-foreground font-mono">
          Analyzed at:{' '}
          {new Date(results.analyzed_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>

      {/* Report Header Title */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mt-2">
        <div className="flex items-center gap-3 group text-left">
          <h1 className="text-2xl font-bold text-foreground tracking-tight select-none">
            {getReportName()}
          </h1>
          {!isSample && (
            <button
              onClick={() => setIsRenameOpen(true)}
              className="opacity-0 group-hover:opacity-100 flex items-center gap-1 text-[10px] text-accent font-semibold px-2 py-0.5 rounded hover:bg-secondary border border-transparent hover:border-border transition-all cursor-pointer"
              title="Rename display name"
            >
              <Edit2 className="w-2.5 h-2.5" />
              <span>✏ Rename</span>
            </button>
          )}
        </div>
        <div className="text-xs text-muted-foreground font-mono">
          Filename: <span className="font-semibold text-foreground/95">{results.filename || 'workspace.py'}</span>
        </div>
      </div>

      {/* Primary Overview Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Large overall Score Card */}
        <div className="relative">
          <ScoreCard
            score={overall.score}
            label={overall.label}
            title="Overall Engineering Quality"
            summary={overall.summary}
            size="lg"
          />
          <div className="absolute top-4 right-4 z-10">
            <Badge variant="outline" className="px-2 py-0.5 text-[9px] font-mono capitalize text-accent bg-accent/5 border-accent/20">
              {submission?.language || 'python'}
            </Badge>
          </div>
        </div>

        {/* Core Dimensions Cards (Readability, Maintainability, Complexity) */}
        <div className="md:col-span-2 grid grid-cols-1 sm:grid-cols-3 gap-4">
          <ScoreCard
            score={readability.score}
            title="Readability"
            summary={dimensions.readability?.summary}
            size="md"
            glow={false}
          />
          <ScoreCard
            score={maintainability.score}
            title="Maintainability"
            summary={dimensions.maintainability?.summary}
            size="md"
            glow={false}
          />
          <ScoreCard
            score={complexity.score}
            title="Complexity Index"
            summary={dimensions.complexity?.summary}
            size="md"
            glow={false}
          />
        </div>
      </div>

      {/* Main Report Dashboard */}
      <div className="grid grid-cols-1 xl:grid-cols-5 gap-6">
        {/* Left Column (3/5): Charts & Code editor workspace */}
        <div className="xl:col-span-3 space-y-6">
          {/* Charts section */}
          <Card>
            <CardHeader className="pb-2 border-b border-border/40">
              <CardTitle className="text-sm font-semibold flex items-center gap-2 text-foreground">
                <BarChart className="w-4 h-4 text-accent" />
                Comparative Quality Analytics
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Radar Chart */}
              <div>
                <div className="text-xs font-semibold text-muted-foreground text-center mb-2 uppercase tracking-wide">
                  Dimension Overlap
                </div>
                <DimensionRadarChart radarData={radarChartData} />
              </div>

              {/* Bar Chart */}
              <div>
                <div className="text-xs font-semibold text-muted-foreground text-center mb-2 uppercase tracking-wide">
                  Analyzer Metric Breakdown
                </div>
                <AnalyzerBarChart barData={barChartData} />
              </div>

              {/* Trend Chart (Historical analytics placeholder) */}
              <div className="md:col-span-2 border-t border-border/40 pt-4">
                <div className="text-xs font-semibold text-muted-foreground text-left mb-2 uppercase tracking-wide flex items-center gap-1.5">
                  <TrendingUp className="w-3.5 h-3.5 text-accent" />
                  Simulated Code Quality Trend (History)
                </div>
                <HistoricalTrendChart />
              </div>
            </CardContent>
          </Card>

          {/* Reference Source code workspace */}
          <div className="h-[420px] flex flex-col">
            <div className="mb-2 flex items-center justify-between text-xs text-muted-foreground">
              <span className="flex items-center gap-1">
                <FileCode className="w-3.5 h-3.5 text-muted-foreground" />
                Submitted Code Reference
              </span>
              <span className="font-mono text-[10px] text-muted-foreground/60">
                Click any line badge on findings to center
              </span>
            </div>
            <div className="flex-1 min-h-0">
              {cachedCode ? (
                <CodeEditor
                  value={cachedCode}
                  language="python"
                  readOnly={true}
                  highlightLine={highlightLine}
                />
              ) : (
                <div className="h-full border border-border rounded-lg flex items-center justify-center text-muted-foreground font-mono text-xs">
                  Original code not cached in this browser.
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right Column (2/5): Telemetry values, key findings, or AI Coach */}
        <div className="xl:col-span-2 flex flex-col gap-6">
          {/* Tab Selector Segmented Control */}
          <div className="bg-secondary/40 border border-border/60 p-0.5 rounded-lg flex items-center justify-between font-mono text-[10px] uppercase tracking-wider shrink-0 select-none">
            <button
              onClick={() => setActiveRightTab('telemetry')}
              className={`flex-1 py-1.5 rounded-md text-center font-semibold transition-all relative cursor-pointer ${
                activeRightTab === 'telemetry' ? 'bg-primary text-primary-foreground shadow-sm' : 'text-muted-foreground hover:text-foreground'
              }`}
            >
              Telemetry & Findings
            </button>
            <button
              onClick={() => setActiveRightTab('ai-coach')}
              className={`flex-1 py-1.5 rounded-md text-center font-semibold transition-all relative cursor-pointer ${
                activeRightTab === 'ai-coach' ? 'bg-primary text-primary-foreground shadow-sm' : 'text-muted-foreground hover:text-foreground'
              }`}
            >
              AI Engineering Coach
            </button>
          </div>

          {activeRightTab === 'telemetry' ? (
            <>
              {/* Key Findings Listing */}
              <Card className="flex flex-col max-h-[480px]">
                <CardHeader className="pb-3 border-b border-border/40 shrink-0">
                  <CardTitle className="text-sm font-semibold flex items-center gap-2 text-foreground">
                    <AlertOctagon className="w-4 h-4 text-amber-600" />
                    Quality Findings & Warnings ({allFindings.length})
                  </CardTitle>
                </CardHeader>
                <CardContent className="flex-1 overflow-y-auto pt-4 space-y-3 pr-2">
                  {allFindings.length === 0 ? (
                    <div className="text-center py-16 text-muted-foreground text-xs flex flex-col items-center justify-center gap-2">
                      <Sparkles className="w-6 h-6 text-accent" />
                      <span>No architectural or quality issues flagged!</span>
                      <span className="text-[10px] text-slate-400 block">
                        Your code meets optimal design standards.
                      </span>
                    </div>
                  ) : (
                    allFindings.map((finding, idx) => (
                      <IssueCard
                        key={idx}
                        finding={finding}
                        metricName={finding.metricName}
                        onLineClick={handleLineClick}
                      />
                    ))
                  )}
                </CardContent>
              </Card>

              {/* Telemetry Cards Grid */}
              <div className="space-y-4 text-left">
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider font-mono">
                  Detailed Metric Telemetry
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-start">
                  {results.metrics.map((metric) => (
                    <MetricCard
                      key={metric.metric_name}
                      name={metric.metric_name}
                      score={metric.score}
                      rawValues={metric.raw_values}
                      findingsCount={metric.findings.length}
                      weight={
                        dimensions.overall_quality?.metric_weights?.[metric.metric_name] ||
                        dimensions.readability?.metric_weights?.[metric.metric_name] ||
                        dimensions.maintainability?.metric_weights?.[metric.metric_name] ||
                        dimensions.complexity?.metric_weights?.[metric.metric_name] ||
                        0.15
                      }
                    />
                  ))}
                </div>
              </div>
            </>
          ) : (
            <div className="flex-1 min-h-[500px]">
              <AICoach submissionId={submissionId} />
            </div>
          )}
        </div>
      </div>

      {!isSample && (
        <RenameModal
          isOpen={isRenameOpen}
          onClose={() => setIsRenameOpen(false)}
          submissionId={submissionId}
          currentName={getReportName()}
          onRenameSuccess={handleRenameSuccess}
        />
      )}
    </div>
  );
}
