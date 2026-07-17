'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import {
  LayoutDashboard,
  Code2,
  History,
  BarChart3,
  Trophy,
  Settings,
  Server,
  Database,
  CheckCircle2,
  XCircle,
  Activity,
  LogOut
} from 'lucide-react';
import { useHealth } from '@/hooks/use-submissions';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/context/auth-context';

const NAVIGATION_ITEMS = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard, activePaths: ['/dashboard'] },
  { name: 'Analyze Code', href: '/analyze', icon: Code2, activePaths: ['/analyze'] },
  { name: 'History', href: '/history', icon: History, activePaths: ['/history'] },
  { name: 'Benchmarks', href: '#', icon: BarChart3, disabled: true },
  { name: 'Interview Mode', href: '#', icon: Trophy, disabled: true },
  { name: 'Settings', href: '/settings', icon: Settings, activePaths: ['/settings'] },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { data: health, isLoading, isError } = useHealth();
  const { user, logout } = useAuth();

  const handleLogout = () => {
    logout();
    router.push('/');
  };

  const getInitials = (name: string) => {
    if (!name) return 'U';
    const parts = name.trim().split(/\s+/);
    if (parts.length === 1) return parts[0].substring(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  };

  return (
    <aside className="w-64 border-r border-border bg-card flex flex-col h-screen shrink-0 text-foreground/80 select-none transition-colors duration-300">
      {/* Brand Logo Header */}
      <div className="border-b border-border">
        <Link
          href="/"
          className="h-16 flex items-center px-6 gap-2.5 hover:bg-secondary/40 focus-visible:bg-secondary/50 focus-visible:ring-1 focus-visible:ring-accent/50 outline-none transition-all duration-200 cursor-pointer w-full flex text-left font-sans"
          aria-label="CodeGauge Home"
        >
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center font-bold text-primary-foreground shadow-md shadow-primary/10 shrink-0">
            <svg className="w-5 h-5 text-accent-foreground" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" />
              <path d="M12 12l5-5" strokeLinecap="round" />
              <circle cx="12" cy="12" r="1.5" fill="currentColor" />
            </svg>
          </div>
          <div>
            <span className="font-bold text-foreground tracking-tight text-base">CodeGauge</span>
          </div>
        </Link>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-4 py-6 space-y-1">
        {NAVIGATION_ITEMS.map((item) => {
          const isActive = item.activePaths
            ? item.activePaths.some(p => pathname.startsWith(p))
            : false;

          const LinkComponent = (
            <span
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                item.disabled
                  ? 'text-muted-foreground/60 cursor-not-allowed opacity-50'
                  : isActive
                  ? 'bg-accent/10 text-accent border border-accent/20 font-semibold'
                  : 'hover:bg-secondary hover:text-foreground cursor-pointer'
              }`}
            >
              <item.icon className={`w-4 h-4 ${isActive ? 'text-accent' : 'text-muted-foreground'}`} />
              <span className="flex-1 text-left">{item.name}</span>
              {item.disabled && (
                <span className="text-[10px] font-semibold text-muted-foreground/60 uppercase tracking-wider font-mono">
                  Soon
                </span>
              )}
            </span>
          );

          if (item.disabled) {
            return (
              <div key={item.name} title="Coming soon in Phase 2">
                {LinkComponent}
              </div>
            );
          }

          return (
            <Link key={item.name} href={item.href} className="block">
              {LinkComponent}
            </Link>
          );
        })}
      </nav>

      {/* User Profile Box (matching sidebar design style exactly) */}
      <div className="p-4 border-t border-border bg-secondary/10">
        {user ? (
          <div className="flex items-center justify-between">
            <div className="flex items-center min-w-0 flex-1">
              <div className="w-8 h-8 rounded-lg bg-accent/20 border border-accent/30 text-accent flex items-center justify-center font-bold text-xs font-mono shrink-0 select-none">
                {getInitials(user.name)}
              </div>
              <div className="flex-1 min-w-0 text-left ml-2.5">
                <span className="text-xs font-semibold text-foreground block truncate" title={user.name}>
                  {user.name}
                </span>
                <span className="text-[10px] text-muted-foreground block truncate" title={user.email}>
                  {user.email}
                </span>
              </div>
            </div>
            <button
              onClick={handleLogout}
              className="text-muted-foreground hover:text-destructive p-1 rounded-md hover:bg-secondary transition-all cursor-pointer shrink-0"
              title="Log out"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        ) : (
          <div className="flex items-center justify-between gap-3">
            <div className="text-left flex-1 min-w-0">
              <span className="text-xs font-semibold text-foreground block">
                Guest Session
              </span>
              <span className="text-[9px] text-muted-foreground block truncate">
                Sign in to save history
              </span>
            </div>
            <Link href="/login">
              <Button size="sm" className="h-7 px-2.5 text-[10px] font-mono">
                Sign In
              </Button>
            </Link>
          </div>
        )}
      </div>

      {/* Backend Health Status Card */}
      <div className="p-4 border-t border-border bg-secondary/30 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-1.5 text-xs text-muted-foreground font-medium">
            <Activity className="w-3.5 h-3.5 text-muted-foreground/80" />
            <span>Platform Status</span>
          </div>
          {isLoading ? (
            <span className="flex h-2 w-2 relative">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-slate-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-slate-400"></span>
            </span>
          ) : isError || !health?.status ? (
            <Badge variant="destructive" className="px-1.5 py-0 text-[10px]">
              Offline
            </Badge>
          ) : (
            <Badge
              variant={health.status === 'ok' ? 'success' : 'warning'}
              className="px-1.5 py-0 text-[10px]"
            >
              {health.status === 'ok' ? 'Healthy' : 'Degraded'}
            </Badge>
          )}
        </div>

        <div className="space-y-1.5 text-[11px] font-mono border-t border-border/45 pt-2.5">
          <div className="flex items-center justify-between text-muted-foreground">
            <span className="flex items-center gap-1">
              <Server className="w-3 h-3 text-muted-foreground" />
              API Server:
            </span>
            <span className={isLoading ? 'text-muted-foreground' : isError ? 'text-destructive font-semibold' : 'text-foreground/90 font-semibold'}>
              {isLoading ? '...' : isError ? 'Offline' : `v${health?.version || '1.0.0'}`}
            </span>
          </div>

          <div className="flex items-center justify-between text-muted-foreground">
            <span className="flex items-center gap-1">
              <Database className="w-3 h-3 text-muted-foreground" />
              Database:
            </span>
            <span className="flex items-center gap-1 font-semibold">
              {isLoading ? (
                <span className="text-muted-foreground">...</span>
              ) : isError || health?.db !== 'ok' ? (
                <span className="text-destructive flex items-center gap-0.5 font-semibold">
                  <XCircle className="w-2.5 h-2.5" /> Disconnected
                </span>
              ) : (
                <span className="text-success flex items-center gap-0.5 font-semibold">
                  <CheckCircle2 className="w-2.5 h-2.5" /> Connected
                </span>
              )}
            </span>
          </div>
        </div>

        {!isLoading && health?.registered_analyzers && (
          <div className="text-[10px] text-muted-foreground border-t border-border/30 pt-2">
            <div className="mb-1 font-semibold text-muted-foreground/80 uppercase tracking-wider text-[9px] text-left">
              Active Analyzers ({health.registered_analyzers.length})
            </div>
            <div className="flex flex-wrap gap-1">
              {health.registered_analyzers.map((analyzer) => (
                <span
                  key={analyzer}
                  className="bg-secondary text-foreground/80 border border-border/60 px-1 py-0.2 rounded font-mono text-[9px]"
                >
                  {analyzer}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
