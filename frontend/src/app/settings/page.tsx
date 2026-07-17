'use client';

import React, { useState, useEffect } from 'react';
import { useTheme } from 'next-themes';
import {
  Settings as SettingsIcon,
  User,
  Key,
  Palette,
  Eye,
  EyeOff,
  Copy,
  Check,
  ToggleLeft,
  Sliders,
  Sparkles
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import Navbar from '@/components/navigation/navbar';
import { useAuth } from '@/context/auth-context';

export default function SettingsPage() {
  const { user } = useAuth();
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  // Profile fields state
  const [name, setName] = useState(user?.name || 'Guest User');
  const [email, setEmail] = useState(user?.email || 'guest@codegauge.ai');

  // API token state
  const [apiToken, setApiToken] = useState('cg_live_9a8f27c81d39b4f5a60c7d8e9f01a2b3');
  const [revealToken, setRevealToken] = useState(false);
  const [copied, setCopied] = useState(false);

  // Static checker rules states
  const [rules, setRules] = useState({
    checkComplexity: true,
    checkNesting: true,
    checkNaming: true,
    checkDuplication: true,
    checkCohesion: true,
  });

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleCopyToken = () => {
    navigator.clipboard.writeText(apiToken);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleRegenerateToken = () => {
    if (confirm('Are you sure you want to regenerate your API token? Any existing integrations using the old token will break.')) {
      const hex = Array.from({ length: 32 }, () => Math.floor(Math.random() * 16).toString(16)).join('');
      setApiToken(`cg_live_${hex}`);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Navbar />

      <main className="flex-1 p-6 max-w-4xl w-full mx-auto space-y-6 select-none font-sans">
        
        {/* Title Block */}
        <div className="text-left">
          <h1 className="text-2xl font-bold tracking-tight text-foreground flex items-center gap-2">
            <SettingsIcon className="w-6 h-6 text-accent" />
            <span>Settings</span>
          </h1>
          <p className="text-muted-foreground text-sm mt-1">
            Manage your account settings, developer tokens, and editor theme configurations.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          
          {/* Settings Nav Sidebar */}
          <div className="space-y-1.5 md:col-span-1 text-left">
            <div className="p-3 bg-secondary/20 rounded-lg text-xs font-semibold text-muted-foreground/80 uppercase tracking-wider">
              Sections
            </div>
            <a href="#profile" className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-foreground/80 hover:bg-secondary font-medium transition-all">
              <User className="w-4 h-4 text-muted-foreground" />
              <span>Profile Details</span>
            </a>
            <a href="#theme" className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-foreground/80 hover:bg-secondary font-medium transition-all">
              <Palette className="w-4 h-4 text-muted-foreground" />
              <span>Appearance</span>
            </a>
            <a href="#api" className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-foreground/80 hover:bg-secondary font-medium transition-all">
              <Key className="w-4 h-4 text-muted-foreground" />
              <span>Developer Keys</span>
            </a>
            <a href="#rules" className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-foreground/80 hover:bg-secondary font-medium transition-all">
              <Sliders className="w-4 h-4 text-muted-foreground" />
              <span>Checker Settings</span>
            </a>
          </div>

          {/* Right side Form Panels */}
          <div className="md:col-span-2 space-y-6">
            
            {/* Panel 1: Profile Details */}
            <div id="profile" className="bg-card border border-border/80 rounded-xl p-6 text-left shadow-sm space-y-4 transition-colors">
              <h3 className="text-sm font-bold text-foreground flex items-center gap-2">
                <User className="w-4 h-4 text-accent" />
                <span>User Profile</span>
              </h3>
              <div className="grid grid-cols-1 gap-4">
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">Full Name</label>
                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-background text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-accent"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-muted-foreground block mb-1">Email Address</label>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full h-9 px-3 rounded-lg border border-border bg-background text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-accent"
                  />
                </div>
              </div>
              <Button size="sm" className="bg-primary text-primary-foreground hover:bg-primary/90 mt-2 cursor-pointer font-sans">
                Save Profile
              </Button>
            </div>

            {/* Panel 2: Theme / Appearance config */}
            <div id="theme" className="bg-card border border-border/80 rounded-xl p-6 text-left shadow-sm space-y-4 transition-colors">
              <h3 className="text-sm font-bold text-foreground flex items-center gap-2">
                <Palette className="w-4 h-4 text-accent" />
                <span>Appearance Theme</span>
              </h3>
              <p className="text-muted-foreground text-xs leading-relaxed">
                Select your preferred interface appearance. Warm colors are utilized in light mode, with a clean gray-indigo layout in dark mode.
              </p>
              
              {mounted && (
                <div className="grid grid-cols-3 gap-3 pt-2">
                  {[
                    { id: 'light', name: 'Light Mode', desc: 'Warm ivory' },
                    { id: 'dark', name: 'Dark Mode', desc: 'Deep grays/slate' },
                    { id: 'system', name: 'System Mode', desc: 'Syncs with OS' },
                  ].map((t) => (
                    <button
                      key={t.id}
                      onClick={() => setTheme(t.id)}
                      className={`p-4 rounded-xl border text-left flex flex-col justify-between cursor-pointer transition-all ${
                        theme === t.id
                          ? 'border-accent bg-accent/5 ring-1 ring-accent'
                          : 'border-border bg-background hover:bg-secondary/40'
                      }`}
                    >
                      <span className="text-xs font-bold text-foreground block">{t.name}</span>
                      <span className="text-[10px] text-muted-foreground block mt-1">{t.desc}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Panel 3: Developer Keys */}
            <div id="api" className="bg-card border border-border/80 rounded-xl p-6 text-left shadow-sm space-y-4 transition-colors">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-foreground flex items-center gap-2">
                  <Key className="w-4 h-4 text-accent" />
                  <span>Developer Token</span>
                </h3>
                <Badge variant="outline" className="px-1.5 py-0 text-[10px] uppercase font-mono tracking-wider">
                  Live
                </Badge>
              </div>
              <p className="text-muted-foreground text-xs leading-relaxed">
                Use this token to query CodeGauge static analyzer checks directly from your local terminal/CI workflows.
              </p>

              <div className="flex gap-2 items-center">
                <div className="relative flex-1">
                  <input
                    type={revealToken ? 'text' : 'password'}
                    value={apiToken}
                    readOnly
                    className="w-full h-9 pl-3 pr-10 rounded-lg border border-border bg-secondary/30 text-xs font-mono text-foreground focus:outline-none"
                  />
                  <button
                    onClick={() => setRevealToken(!revealToken)}
                    className="absolute right-3 top-2.5 text-muted-foreground hover:text-foreground cursor-pointer"
                  >
                    {revealToken ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                <Button
                  onClick={handleCopyToken}
                  variant="outline"
                  size="icon"
                  className="h-9 w-9 border-border cursor-pointer flex items-center justify-center"
                  title="Copy token"
                >
                  {copied ? <Check className="w-4 h-4 text-success" /> : <Copy className="w-4 h-4" />}
                </Button>
              </div>

              <div className="pt-2">
                <Button
                  onClick={handleRegenerateToken}
                  variant="ghost"
                  size="sm"
                  className="text-xs text-muted-foreground hover:text-foreground cursor-pointer hover:bg-secondary"
                >
                  Regenerate API Token
                </Button>
              </div>
            </div>

            {/* Panel 4: Checker Rules */}
            <div id="rules" className="bg-card border border-border/80 rounded-xl p-6 text-left shadow-sm space-y-4 transition-colors">
              <h3 className="text-sm font-bold text-foreground flex items-center gap-2">
                <Sliders className="w-4 h-4 text-accent" />
                <span>Static Checker Rules</span>
              </h3>
              <p className="text-muted-foreground text-xs leading-relaxed">
                Toggle specific metrics to configure the rules checked during AST parsing. Disable items to exclude them from the engineering scorecard.
              </p>

              <div className="divide-y divide-border/60">
                {[
                  { id: 'checkComplexity', label: 'Complexity Checker', desc: 'Flag methods exceeding 10 cyclomatic complexity.' },
                  { id: 'checkNesting', label: 'Nesting Depth Checker', desc: 'Identify nested control flows exceeding 3 levels.' },
                  { id: 'checkNaming', label: 'Naming Conventions Checker', desc: 'Flag variables/methods using improper naming cases.' },
                  { id: 'checkDuplication', label: 'Duplication Finder', desc: 'Locate and report structural clones and duplicated blocks.' },
                  { id: 'checkCohesion', label: 'Cohesion Checker', desc: 'Flag mixed abstractions or variable sprawls.' },
                ].map((rule) => (
                  <div key={rule.id} className="py-3 flex items-center justify-between gap-4">
                    <div className="text-left">
                      <span className="text-xs font-bold text-foreground block">{rule.label}</span>
                      <span className="text-[10px] text-muted-foreground block mt-0.5">{rule.desc}</span>
                    </div>
                    <button
                      onClick={() => setRules(prev => ({ ...prev, [rule.id]: !prev[rule.id as keyof typeof prev] }))}
                      className="cursor-pointer"
                    >
                      <div className={`w-10 h-6 rounded-full p-0.5 transition-colors ${
                        rules[rule.id as keyof typeof rules] ? 'bg-accent' : 'bg-secondary'
                      }`}>
                        <div className={`w-5 h-5 rounded-full bg-card shadow-sm transition-transform ${
                          rules[rule.id as keyof typeof rules] ? 'translate-x-4' : 'translate-x-0'
                        }`} />
                      </div>
                    </button>
                  </div>
                ))}
              </div>
            </div>

          </div>

        </div>

      </main>
    </div>
  );
}
