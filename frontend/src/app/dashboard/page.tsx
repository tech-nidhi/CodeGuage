'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion } from 'framer-motion';
import {
  LayoutDashboard,
  Code2,
  History as HistoryIcon,
  Activity,
  Award,
  Zap,
  Clock,
  ArrowRight,
  TrendingUp,
  FileCode,
  ShieldCheck
} from 'lucide-react';
import { useRecentSubmissions } from '@/hooks/use-submissions';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import Navbar from '@/components/navigation/navbar';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts';

export default function Dashboard() {
  const { history } = useRecentSubmissions();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Filter completed submissions
  const completedSubmissions = history.filter(
    (item) => item.status === 'completed' && item.score !== undefined
  );

  // Stats calculation
  const totalScans = history.length;
  const avgScore =
    completedSubmissions.length > 0
      ? Math.round(
          completedSubmissions.reduce((sum, item) => sum + (item.score || 0), 0) /
            completedSubmissions.length
        )
      : null;

  const activeLanguage =
    history.length > 0
      ? history.reduce((acc, curr) => {
          acc[curr.language] = (acc[curr.language] || 0) + 1;
          return acc;
        }, {} as Record<string, number>)
      : null;

  const topLanguage = activeLanguage
    ? Object.entries(activeLanguage).sort((a, b) => b[1] - a[1])[0]?.[0]
    : 'None';

  // Prepare chart data (reverse chronologically or chronologically)
  const chartData = [...completedSubmissions]
    .reverse()
    .map((item, index) => ({
      index: index + 1,
      score: item.score,
      date: new Date(item.submittedAt).toLocaleDateString(undefined, {
        month: 'short',
        day: 'numeric',
      }),
    }));

  const stats = [
    {
      name: 'Total Code Scans',
      value: totalScans,
      description: 'Analyses recorded locally',
      icon: Activity,
      color: 'text-accent',
    },
    {
      name: 'Average Quality Score',
      value: avgScore !== null ? `${avgScore}/100` : '—',
      description: completedSubmissions.length > 0 ? 'Good average quality' : 'No analyses yet',
      icon: Award,
      color: 'text-success',
    },
    {
      name: 'Top Language',
      value: topLanguage.charAt(0).toUpperCase() + topLanguage.slice(1),
      description: 'Most frequently submitted',
      icon: FileCode,
      color: 'text-info',
    },
    {
      name: 'System Health',
      value: '100%',
      description: 'Static checkers fully operational',
      icon: ShieldCheck,
      color: 'text-emerald-500',
    },
  ];

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Navbar />

      <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6 select-none font-sans">
        
        {/* Intro Banner */}
        <div className="bg-card border border-border/80 rounded-xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4 transition-colors">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-foreground">Welcome to CodeGauge</h1>
            <p className="text-muted-foreground text-sm mt-1">
              Measure and monitor the readability, maintainability, and complexity of your codebases.
            </p>
          </div>
          <Link href="/analyze">
            <Button className="flex items-center gap-2 cursor-pointer bg-primary text-primary-foreground hover:bg-primary/90 font-sans shadow-md shadow-primary/10 shrink-0">
              <span>Start New Scan</span>
              <Code2 className="w-4 h-4" />
            </Button>
          </Link>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((stat, idx) => (
            <motion.div
              key={stat.name}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className="bg-card border border-border/80 rounded-xl p-5 flex items-start justify-between transition-colors shadow-sm"
            >
              <div className="space-y-1.5 text-left">
                <span className="text-xs text-muted-foreground font-semibold uppercase tracking-wider block">
                  {stat.name}
                </span>
                <span className="text-2xl font-extrabold text-foreground block">
                  {stat.value}
                </span>
                <span className="text-[10px] text-muted-foreground block">
                  {stat.description}
                </span>
              </div>
              <div className={`p-2.5 rounded-lg bg-secondary/40 shrink-0 ${stat.color}`}>
                <stat.icon className="w-5 h-5" />
              </div>
            </motion.div>
          ))}
        </div>

        {/* Dashboard Panels */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          {/* Left panel: Quality Trends chart (7 cols) */}
          <div className="lg:col-span-8 bg-card border border-border/80 rounded-xl p-6 flex flex-col text-left transition-colors shadow-sm min-h-[380px]">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h3 className="text-base font-bold text-foreground">Quality Score History</h3>
                <p className="text-muted-foreground text-xs mt-0.5">
                  Visualizing aggregate scan trends over time.
                </p>
              </div>
              <div className="flex items-center gap-1.5 text-xs text-success font-semibold">
                <TrendingUp className="w-4 h-4" />
                <span>Steady Progression</span>
              </div>
            </div>

            <div className="flex-1 w-full min-h-[250px]">
              {mounted && chartData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <defs>
                      <linearGradient id="scoreGlow" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="var(--accent)" stopOpacity={0.25} />
                        <stop offset="95%" stopColor="var(--accent)" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--border)" className="opacity-50" />
                    <XAxis dataKey="date" stroke="var(--muted-foreground)" fontSize={10} tickLine={false} axisLine={false} />
                    <YAxis domain={[0, 100]} stroke="var(--muted-foreground)" fontSize={10} tickLine={false} axisLine={false} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: 'var(--card)',
                        borderColor: 'var(--border)',
                        borderRadius: '8px',
                        color: 'var(--foreground)',
                        fontSize: '11px',
                        fontFamily: 'Inter, sans-serif',
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="score"
                      stroke="var(--accent)"
                      strokeWidth={2}
                      fillOpacity={1}
                      fill="url(#scoreGlow)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-full w-full flex flex-col items-center justify-center text-muted-foreground text-xs">
                  <TrendingUp className="w-8 h-8 text-muted-foreground/30 mb-2" />
                  <span>No completed scans found in local history.</span>
                  <Link href="/analyze" className="text-accent font-semibold hover:underline mt-1 block">
                    Submit code to view trends.
                  </Link>
                </div>
              )}
            </div>
          </div>

          {/* Right panel: Recent submissions list (4 cols) */}
          <div className="lg:col-span-4 bg-card border border-border/80 rounded-xl p-6 flex flex-col text-left transition-colors shadow-sm">
            <h3 className="text-base font-bold text-foreground mb-4">Recent Submissions</h3>
            <div className="space-y-3.5 overflow-y-auto max-h-[300px] flex-1">
              {history.length > 0 ? (
                history.slice(0, 5).map((item) => (
                  <div
                    key={item.id}
                    className="flex items-center justify-between p-3 rounded-lg border border-border/50 hover:bg-secondary/40 transition-all cursor-pointer"
                  >
                    <Link href={`/analyze/${item.id}`} className="flex items-center min-w-0 flex-1">
                      <div className="w-8 h-8 rounded-lg bg-secondary/50 flex items-center justify-center text-muted-foreground shrink-0 select-none">
                        <FileCode className="w-4 h-4" />
                      </div>
                      <div className="ml-3 min-w-0 text-left">
                        <span className="text-xs font-semibold text-foreground block truncate">
                          Workspace.{item.language === 'python' ? 'py' : item.language === 'java' ? 'java' : 'cpp'}
                        </span>
                        <span className="text-[10px] text-muted-foreground flex items-center gap-1.5 mt-0.5">
                          <Clock className="w-3 h-3 shrink-0" />
                          {new Date(item.submittedAt).toLocaleDateString(undefined, {
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </span>
                      </div>
                    </Link>

                    <div className="flex items-center gap-2">
                      <Badge variant="outline" className="px-1.5 py-0 text-[9px] uppercase tracking-wider font-mono">
                        {item.language}
                      </Badge>
                      {item.status === 'completed' && item.score !== undefined ? (
                        <span className="w-7 h-7 rounded-full bg-success/15 text-success flex items-center justify-center text-xs font-bold shrink-0">
                          {item.score}
                        </span>
                      ) : item.status === 'failed' ? (
                        <span className="w-7 h-7 rounded-full bg-destructive/15 text-destructive flex items-center justify-center text-xs font-bold shrink-0" title="Analysis Failed">
                          ✕
                        </span>
                      ) : (
                        <span className="flex h-2 w-2 relative shrink-0 mr-2">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-slate-400 opacity-75"></span>
                          <span className="relative inline-flex rounded-full h-2 w-2 bg-slate-400"></span>
                        </span>
                      )}
                    </div>
                  </div>
                ))
              ) : (
                <div className="h-full w-full flex flex-col items-center justify-center text-muted-foreground text-xs py-10">
                  <Clock className="w-8 h-8 text-muted-foreground/30 mb-2" />
                  <span>No recent activity.</span>
                </div>
              )}
            </div>

            {history.length > 5 && (
              <div className="mt-4 pt-3 border-t border-border/50 text-center">
                <Link href="/history" className="text-xs text-accent font-semibold flex items-center justify-center gap-1 hover:underline">
                  <span>View full history</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            )}
          </div>

        </div>

      </main>
    </div>
  );
}
