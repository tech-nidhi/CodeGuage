'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Mail, KeyRound, User, AlertCircle, Loader2, ArrowLeft, CheckCircle2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  CardFooter
} from '@/components/ui/card';
import { useAuth } from '@/context/auth-context';

export default function SignupPage() {
  const router = useRouter();
  const { signup, isAuthenticated } = useAuth();
  
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  
  const [validationError, setValidationError] = useState<string | null>(null);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  React.useEffect(() => {
    if (isAuthenticated) {
      router.push('/analyze');
    }
  }, [isAuthenticated, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setValidationError(null);
    setSubmitError(null);

    if (!name.trim() || !email.trim() || !password.trim() || !confirmPassword.trim()) {
      setValidationError('Please populate all registration details.');
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setValidationError('Please enter a valid email address.');
      return;
    }

    if (password.length < 6) {
      setValidationError('Password must be at least 6 characters in length.');
      return;
    }

    if (password !== confirmPassword) {
      setValidationError('Passwords do not match.');
      return;
    }

    setIsSubmitting(true);
    try {
      await signup(name, email, password);
      router.push('/analyze');
    } catch (err: any) {
      setSubmitError(err?.message || 'Failed to create account. Please try again.');
      setIsSubmitting(false);
    }
  };

  return (
    <div className="flex-1 min-h-screen grid grid-cols-1 lg:grid-cols-12 bg-background">
      
      {/* Left Column: CodeGauge Editorial Branding Panel (5 Cols, Hidden on Mobile) */}
      <div className="hidden lg:flex lg:col-span-5 bg-secondary/10 border-r border-border p-12 flex-col justify-between text-left">
        
        {/* Top Header Logo */}
        <div>
          <Link href="/" className="inline-flex items-center gap-2.5 hover:opacity-90 transition-opacity">
            <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center text-primary-foreground shadow-md shadow-primary/10">
              <svg className="w-5 h-5 text-accent-foreground" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" />
                <path d="M12 12l5-5" strokeLinecap="round" />
                <circle cx="12" cy="12" r="1.5" fill="currentColor" />
              </svg>
            </div>
            <span className="font-bold text-foreground font-sans tracking-tight text-lg">CodeGauge</span>
          </Link>
        </div>

        {/* Center illustration & copy */}
        <div className="space-y-8 my-auto">
          <div className="space-y-4">
            <h2 className="text-3xl font-bold tracking-tight text-foreground font-sans leading-[1.15]">
              Measure <br />
              Engineering Quality. <br />
              <span className="text-accent font-serif italic font-normal tracking-wide">Beyond Acceptance.</span>
            </h2>
            <p className="text-muted-foreground text-sm leading-relaxed font-sans max-w-sm">
              Evaluate code complexity, maintainability, naming formatting conventions, and logic duplication using deterministic AST parsers.
            </p>
          </div>

          {/* Central Logo Illustration */}
          <div className="w-44 h-44 rounded-full bg-card border border-border/80 flex items-center justify-center text-accent shadow-sm">
            <svg className="w-20 h-20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
              <circle cx="12" cy="12" r="10" strokeWidth="1.5" />
              <path d="M12 12l5-5" strokeLinecap="round" />
              <circle cx="12" cy="12" r="1.5" fill="currentColor" />
            </svg>
          </div>

          {/* Core attributes list */}
          <div className="space-y-3 text-xs font-mono text-muted-foreground">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-accent" />
              <span>AST-Based Semantic Grading</span>
            </div>
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-accent" />
              <span>Line-by-Line Refactoring Insights</span>
            </div>
          </div>
        </div>

        {/* Bottom footer text */}
        <div className="text-[10px] text-slate-500 font-mono">
          © {new Date().getFullYear()} CodeGauge. All rights reserved.
        </div>
      </div>

      {/* Right Column: Authentication Card Form (7 Cols) */}
      <div className="lg:col-span-7 flex flex-col justify-center px-6 py-12 md:py-24 relative">
        <div className="absolute top-6 left-6 z-10 lg:hidden">
          <Link href="/" className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground">
            <ArrowLeft className="w-3.5 h-3.5" /> Back
          </Link>
        </div>

        <div className="w-full max-w-[400px] mx-auto text-left">
          
          {/* Reusing existing Card component from visual system */}
          <Card className="border-border">
            <CardHeader className="space-y-1">
              <CardTitle className="text-2xl font-bold font-sans tracking-tight text-foreground">
                Create an Account
              </CardTitle>
              <CardDescription className="text-xs text-muted-foreground font-sans">
                Set up your Assessment profile workspace.
              </CardDescription>
            </CardHeader>
            
            <CardContent className="space-y-4">
              <form onSubmit={handleSubmit} className="space-y-3 font-sans">
                
                {/* Validation and submission errors */}
                {(validationError || submitError) && (
                  <div className="flex items-start gap-2 bg-rose-50 border border-rose-200 dark:bg-rose-500/10 dark:border-rose-500/20 text-destructive p-3 rounded-lg text-xs font-mono">
                    <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
                    <span>{validationError || submitError}</span>
                  </div>
                )}

                <div className="space-y-1">
                  <label htmlFor="name" className="text-[11px] font-mono font-semibold uppercase tracking-wider text-muted-foreground block">
                    Full Name
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 pl-3 flex items-center text-muted-foreground/60 pointer-events-none">
                      <User className="w-4 h-4" />
                    </span>
                    <input
                      id="name"
                      type="text"
                      placeholder="John Doe"
                      disabled={isSubmitting}
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      className="w-full h-10 pl-9 pr-4 rounded-lg border border-border bg-card text-foreground placeholder-muted-foreground/50 focus:outline-none focus:ring-1 focus:ring-accent text-sm"
                    />
                  </div>
                </div>

                <div className="space-y-1">
                  <label htmlFor="email" className="text-[11px] font-mono font-semibold uppercase tracking-wider text-muted-foreground block">
                    Email Address
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 pl-3 flex items-center text-muted-foreground/60 pointer-events-none">
                      <Mail className="w-4 h-4" />
                    </span>
                    <input
                      id="email"
                      type="email"
                      placeholder="name@workspace.com"
                      disabled={isSubmitting}
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className="w-full h-10 pl-9 pr-4 rounded-lg border border-border bg-card text-foreground placeholder-muted-foreground/50 focus:outline-none focus:ring-1 focus:ring-accent text-sm"
                    />
                  </div>
                </div>

                <div className="space-y-1">
                  <label htmlFor="password" className="text-[11px] font-mono font-semibold uppercase tracking-wider text-muted-foreground block">
                    Password
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 pl-3 flex items-center text-muted-foreground/60 pointer-events-none">
                      <KeyRound className="w-4 h-4" />
                    </span>
                    <input
                      id="password"
                      type="password"
                      placeholder="••••••••"
                      disabled={isSubmitting}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      className="w-full h-10 pl-9 pr-4 rounded-lg border border-border bg-card text-foreground placeholder-muted-foreground/50 focus:outline-none focus:ring-1 focus:ring-accent text-sm"
                    />
                  </div>
                </div>

                <div className="space-y-1">
                  <label htmlFor="confirmPassword" className="text-[11px] font-mono font-semibold uppercase tracking-wider text-muted-foreground block">
                    Confirm Password
                  </label>
                  <div className="relative">
                    <span className="absolute inset-y-0 left-0 pl-3 flex items-center text-muted-foreground/60 pointer-events-none">
                      <KeyRound className="w-4 h-4" />
                    </span>
                    <input
                      id="confirmPassword"
                      type="password"
                      placeholder="••••••••"
                      disabled={isSubmitting}
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      className="w-full h-10 pl-9 pr-4 rounded-lg border border-border bg-card text-foreground placeholder-muted-foreground/50 focus:outline-none focus:ring-1 focus:ring-accent text-sm"
                    />
                  </div>
                </div>

                <Button
                  type="submit"
                  disabled={isSubmitting}
                  className="w-full h-10 font-medium font-sans flex items-center justify-center gap-2 mt-2"
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin text-primary-foreground" />
                      <span>Registering...</span>
                    </>
                  ) : (
                    <span>Continue</span>
                  )}
                </Button>
              </form>

              <div className="relative flex items-center justify-center py-2 select-none">
                <div className="absolute w-full border-t border-border" />
                <span className="relative px-3 bg-card text-[10px] font-mono uppercase tracking-wider text-muted-foreground">
                  or continue with
                </span>
              </div>

              {/* Google signup button */}
              <Button
                variant="outline"
                disabled={isSubmitting}
                onClick={() => {
                  setIsSubmitting(true);
                  setTimeout(() => {
                    signup('Google Dev', 'google.dev@codegauge.com', 'google-oauth');
                  }, 600);
                }}
                className="w-full h-10 flex items-center justify-center gap-2 text-slate-900 hover:text-slate-900"
              >
                <svg className="w-4 h-4 shrink-0" viewBox="0 0 24 24" fill="none">
                  <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
                  <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
                  <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l3.66-2.85z" fill="#FBBC05"/>
                  <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.85c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
                </svg>
                <span>Google</span>
              </Button>
            </CardContent>

            <CardFooter className="justify-center border-t border-border/50 pt-4 text-xs text-muted-foreground font-sans">
              Already have an account?{' '}
              <Link href="/login" className="text-accent hover:underline font-semibold font-mono ml-1">
                Sign In
              </Link>
            </CardFooter>
          </Card>
        </div>
      </div>
    </div>
  );
}
