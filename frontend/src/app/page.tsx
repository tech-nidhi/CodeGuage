'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { motion, useReducedMotion } from 'framer-motion';
import {
  ArrowRight,
  CheckCircle2,
  AlertTriangle,
  Info,
  Shield,
  Activity,
  Cpu,
  Loader2
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { ThemeToggle } from '@/components/theme-toggle';

export default function LandingPage() {
  const prefersReduced = useReducedMotion();
  const shouldReduceMotion = !!prefersReduced;

  // 1. Mouse move parallax tracking (max translate +/- 5px)
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });

  useEffect(() => {
    if (shouldReduceMotion) return;
    const handleMouseMove = (e: MouseEvent) => {
      const x = (e.clientX / window.innerWidth - 0.5) * 10;
      const y = (e.clientY / window.innerHeight - 0.5) * 10;
      setMousePos({ x, y });
    };
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, [shouldReduceMotion]);

  // 2. Score Donut & Text Counter Animation
  const [qualityScore, setQualityScore] = useState(0);

  useEffect(() => {
    if (shouldReduceMotion) {
      setQualityScore(82);
      return;
    }
    let start = 0;
    const duration = 1200; // ms
    const startTime = performance.now();
    const step = (time: number) => {
      const progress = Math.min((time - startTime) / duration, 1);
      const easeProgress = progress * (2 - progress); // Ease out quad
      setQualityScore(Math.round(easeProgress * 82));
      if (progress < 1) {
        requestAnimationFrame(step);
      }
    };
    requestAnimationFrame(step);
  }, [shouldReduceMotion]);

  // 3. Typewriter char limit state
  const totalCodeLength = 370; // total characters in the code representation
  const [charLimit, setCharLimit] = useState(0);

  useEffect(() => {
    if (shouldReduceMotion) {
      setCharLimit(totalCodeLength);
      return;
    }
    const interval = setInterval(() => {
      setCharLimit((prev) => {
        if (prev >= totalCodeLength) {
          clearInterval(interval);
          return totalCodeLength;
        }
        return prev + 3; // Type 3 chars at a time for elegant fluid speed
      });
    }, 15);
    return () => clearInterval(interval);
  }, [shouldReduceMotion]);

  // Slicer syntax highlighter
  let charCounter = 0;
  const renderSlice = (text: string, colorClass: string) => {
    if (charCounter >= charLimit) return null;
    const remaining = charLimit - charCounter;
    const part = text.substring(0, remaining);
    charCounter += text.length;

    const isLastTyped = charCounter >= charLimit && part.length < text.length;

    return (
      <span className={colorClass}>
        {part}
        {isLastTyped && (
          <span className="animate-blink font-sans font-normal text-teal-400">|</span>
        )}
      </span>
    );
  };

  const isTypewritingFinished = charLimit >= totalCodeLength;

  // Staggered hero text variants
  const heroContainerVariants: any = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.15,
        delayChildren: 0.1
      }
    }
  };

  const heroItemVariants: any = {
    hidden: { opacity: 0, y: 15 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { type: 'spring', stiffness: 80, damping: 15 }
    }
  };

  return (
    <div className="flex-1 flex flex-col justify-between min-h-screen relative overflow-x-hidden select-none bg-background transition-colors duration-500">
      
      {/* Dynamic Keyframes Injector */}
      <style jsx global>{`
        @keyframes caretBlink {
          0%, 100% { opacity: 1; }
          50% { opacity: 0; }
        }
        .animate-blink {
          animation: caretBlink 1s step-end infinite;
        }
        @keyframes flow {
          from { stroke-dashoffset: 0; }
          to { stroke-dashoffset: -26; }
        }
        .animate-pulse-dash {
          animation: flow 4s linear infinite;
        }
      `}</style>

      {/* Abstract Delicate Organic Shapes & Wireframe Wave */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none z-0">
        {/* Soft Gray-Green Circular Blob with mouse parallax offset */}
        <motion.div
          animate={shouldReduceMotion ? {} : { x: mousePos.x * -1.2, y: mousePos.y * -1.2 }}
          transition={{ type: 'spring', stiffness: 40, damping: 20 }}
          className="absolute top-[5%] right-[-10%] w-[800px] h-[800px] rounded-full bg-accent/4 dark:bg-accent/2 blur-[80px]"
        />
        <motion.div
          animate={shouldReduceMotion ? {} : { x: mousePos.x * -0.8, y: mousePos.y * -0.8 }}
          transition={{ type: 'spring', stiffness: 40, damping: 20 }}
          className="absolute bottom-[-10%] left-[-15%] w-[700px] h-[700px] rounded-full bg-secondary/35 dark:bg-secondary/10 blur-[90px]"
        />

        {/* Elegant Wireframe Waves (SVG) */}
        <svg className="absolute top-0 right-0 w-full h-[650px] opacity-25 dark:opacity-10" viewBox="0 0 1440 650" fill="none">
          {/* Main dashed flow path */}
          <path
            id="connectorLine"
            d="M500,450 Q750,150 1100,300 T1440,250"
            stroke="var(--accent)"
            strokeWidth="1.2"
            strokeDasharray="6 8"
            className="animate-pulse-dash"
          />
          <path
            d="M480,480 Q760,200 1080,330 T1440,290"
            stroke="var(--accent)"
            strokeWidth="0.8"
            strokeDasharray="4 4"
          />
          <path
            d="M520,420 Q740,120 1120,280 T1440,220"
            stroke="var(--muted-foreground)"
            strokeWidth="0.6"
          />
          
          {/* Flow indicator particle circle */}
          {!shouldReduceMotion && (
            <motion.circle
              r="3.5"
              fill="var(--accent)"
              className="shadow-sm shadow-accent/50"
              animate={{
                offsetDistance: ['0%', '100%']
              }}
              transition={{
                duration: 9,
                repeat: Infinity,
                ease: 'linear'
              }}
              style={{
                offsetPath: 'path("M500,450 Q750,150 1100,300 T1440,250")'
              }}
            />
          )}
        </svg>

        {/* Decorative Dotted Grid on the top right */}
        <div className="absolute top-16 right-16 grid grid-cols-4 gap-2 opacity-20 dark:opacity-10">
          {Array.from({ length: 16 }).map((_, i) => (
            <div key={i} className="w-1.5 h-1.5 rounded-full bg-foreground" />
          ))}
        </div>
      </div>

      <header className="w-full max-w-7xl mx-auto h-20 px-6 md:px-8 flex items-center justify-between shrink-0 z-20">
        <Link
          href="/"
          className="flex items-center gap-2.5 px-3 py-2 -ml-3 rounded-lg hover:bg-secondary/40 focus-visible:bg-secondary/50 focus-visible:ring-1 focus-visible:ring-accent/50 outline-none transition-colors duration-200 cursor-pointer"
          aria-label="CodeGauge Home"
        >
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center text-primary-foreground shadow-md shadow-primary/10 shrink-0">
            <svg className="w-5 h-5 text-accent-foreground" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" />
              <path d="M12 12l5-5" strokeLinecap="round" />
              <circle cx="12" cy="12" r="1.5" fill="currentColor" />
            </svg>
          </div>
          <div>
            <span className="font-bold text-foreground font-sans tracking-tight text-lg">CodeGauge</span>
          </div>
        </Link>
        <div className="flex items-center gap-3">
          <ThemeToggle />
          <Link href="/login">
            <Button variant="ghost" size="sm" className="font-sans text-xs text-muted-foreground hover:text-foreground">
              Sign In
            </Button>
          </Link>
        </div>
      </header>

      {/* Main Grid Hero Workspace */}
      <main className="flex-1 w-full max-w-7xl mx-auto px-6 md:px-8 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center z-10 py-8">
        
        {/* Left Side: Copy and Actions (Staggered Animations) */}
        <motion.div 
          className="lg:col-span-5 space-y-8 text-left"
          variants={heroContainerVariants}
          initial="hidden"
          animate="visible"
        >
          {/* Main Editorial Headline */}
          <motion.h1 
            variants={heroItemVariants}
            className="text-4xl md:text-5xl lg:text-6xl font-bold tracking-tight text-foreground font-sans leading-[1.08] max-w-lg"
          >
            Measure <br />
            Engineering Quality. <br />
            <span className="text-accent font-serif italic font-normal tracking-wide">Elevate Your Code.</span>
          </motion.h1>

          {/* Supporting Copy */}
          <motion.p 
            variants={heroItemVariants}
            className="text-muted-foreground text-sm md:text-base max-w-md leading-relaxed font-sans"
          >
            CodeGauge analyzes your code using static analysis and intelligent metrics to help you write cleaner, safer, and more maintainable code.
          </motion.p>

          {/* Action Call-to-Actions */}
          <motion.div 
            variants={heroItemVariants}
            className="flex flex-row items-center gap-3.5 pt-2"
          >
            <Link href="/analyze">
              <motion.div
                whileHover={shouldReduceMotion ? {} : { y: -2 }}
                transition={{ type: 'spring', stiffness: 300, damping: 10 }}
              >
                <Button size="lg" className="flex items-center gap-2 group bg-primary text-primary-foreground hover:bg-primary/90 font-sans shadow-md hover:shadow-lg hover:shadow-primary/15 transition-shadow cursor-pointer">
                  <span>&lt;/&gt; Analyze My Code</span>
                  <motion.span
                    variants={{
                      hover: { x: 4 }
                    }}
                    className="group-hover:translate-x-1.5 transition-transform"
                  >
                    <ArrowRight className="w-4 h-4" />
                  </motion.span>
                </Button>
              </motion.div>
            </Link>
            <Link href="/dashboard">
              <motion.div
                whileHover={shouldReduceMotion ? {} : { y: -2 }}
                transition={{ type: 'spring', stiffness: 300, damping: 10 }}
              >
                <Button size="lg" variant="outline" className="flex items-center gap-2 border-border bg-card text-foreground hover:bg-secondary cursor-pointer">
                  <span>View Sample Report</span>
                </Button>
              </motion.div>
            </Link>
          </motion.div>
        </motion.div>

        {/* Right Side: Overlapping Editorial Mockup Canvas */}
        <div className="lg:col-span-7 relative w-full h-[520px] md:h-[580px] flex items-center justify-center select-none">
          
          {/* 1. Code Editor mockup window in the background (left/centered) */}
          <motion.div 
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, ease: 'easeOut', delay: 0.1 }}
            className="absolute left-4 md:left-10 top-[120px] w-[340px] md:w-[410px] h-[330px] bg-[#0c1222] border border-slate-900/60 shadow-2xl rounded-xl overflow-hidden flex flex-col text-left"
          >
            {/* Header tab bar */}
            <div className="h-10 border-b border-slate-800 bg-[#0e1628]/80 px-4 flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-rose-500/80" />
                <span className="w-2.5 h-2.5 rounded-full bg-amber-500/80" />
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500/80" />
              </div>
              <span className="text-[10px] font-mono text-slate-500">SearchUtils.java</span>
              <div className="w-4" />
            </div>
            
            {/* Java Code lines (Typewriter Sliced) */}
            <div className="p-5 font-mono text-xs text-slate-400 space-y-1.5 overflow-hidden flex-1 leading-relaxed">
              <div>{renderSlice("public class ", "text-pink-500")}{renderSlice("SearchUtils ", "text-teal-400")}{renderSlice("{", "text-slate-400")}</div>
              <div className="pl-4">{renderSlice("public static int ", "text-pink-500")}{renderSlice("binarySearch", "text-blue-400")}{renderSlice("(int[] arr, int target) {", "text-slate-400")}</div>
              <div className="pl-8">{renderSlice("if ", "text-pink-500")}{renderSlice("(arr == ", "text-slate-400")}{renderSlice("null", "text-amber-500")}{renderSlice(") ", "text-slate-400")}{renderSlice("return ", "text-pink-500")}{renderSlice("-1;", "text-slate-400")}</div>
              <div className="pl-8">{renderSlice("int ", "text-pink-500")}{renderSlice("low = 0, high = arr.length - 1;", "text-slate-400")}</div>
              <div className="pl-8">{renderSlice("while ", "text-pink-500")}{renderSlice("(low <= high) {", "text-slate-400")}</div>
              <div className="pl-12">{renderSlice("int ", "text-pink-500")}{renderSlice("mid = (low + high) >>> 1;", "text-slate-400")}</div>
              <div className="pl-12">{renderSlice("if ", "text-pink-500")}{renderSlice("(arr[mid] == target) ", "text-slate-400")}{renderSlice("return ", "text-pink-500")}{renderSlice("mid;", "text-slate-400")}</div>
              <div className="pl-12">{renderSlice("else if ", "text-pink-500")}{renderSlice("(arr[mid] < target) low = mid + 1;", "text-slate-400")}</div>
              <div className="pl-12">{renderSlice("else ", "text-pink-500")}{renderSlice("high = mid - 1;", "text-slate-400")}</div>
              <div className="pl-8">{renderSlice("}", "text-slate-400")}</div>
              <div className="pl-8">{renderSlice("return ", "text-pink-500")}{renderSlice("-1;", "text-slate-400")}</div>
              <div className="pl-4">{renderSlice("}", "text-slate-400")}</div>
              <div>
                {renderSlice("}", "text-slate-400")}
                {isTypewritingFinished && (
                  <span className="animate-blink font-sans font-normal text-teal-400 ml-0.5">|</span>
                )}
              </div>
            </div>
          </motion.div>

          {/* 2. Top Right: Overall Quality Card (Dual-Nested Parallax + Float Loop) */}
          <motion.div 
            animate={shouldReduceMotion ? {} : { x: mousePos.x, y: mousePos.y }}
            transition={{ type: 'spring', stiffness: 50, damping: 15 }}
            className="absolute right-0 md:right-4 top-[40px] w-[270px] z-10 text-left"
          >
            <motion.div
              animate={shouldReduceMotion ? {} : { y: [0, -8, 0], x: [0, 2, 0] }}
              transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut' }}
              className="bg-card border border-border/80 shadow-xl rounded-xl p-5 glow-card-indigo transition-colors"
            >
              <div className="text-xs font-semibold text-foreground/70 mb-4 tracking-tight">Overall Quality</div>
              <div className="flex items-center gap-4 mb-4">
                {/* Quality Donut Circle (Animate Arc) */}
                <div className="relative w-18 h-18 shrink-0 flex items-center justify-center">
                  <svg className="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
                    <circle cx="18" cy="18" r="16" fill="none" stroke="currentColor" className="text-secondary" strokeWidth="2.5" />
                    <motion.circle 
                      cx="18" 
                      cy="18" 
                      r="16" 
                      fill="none" 
                      stroke="currentColor" 
                      className="text-success" 
                      strokeWidth="2.5" 
                      strokeLinecap="round" 
                      initial={{ strokeDasharray: '0 100', strokeDashoffset: 100.5 }}
                      animate={{ strokeDasharray: '100 100', strokeDashoffset: 18 }}
                      transition={{ duration: 1.4, ease: 'easeOut', delay: 0.2 }}
                    />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-lg font-bold text-foreground tabular-nums">{qualityScore}</span>
                    <span className="text-[9px] text-muted-foreground -mt-1">/100</span>
                  </div>
                </div>
                <div>
                  <div className="text-sm font-bold text-success">Good</div>
                  <div className="text-[10px] text-muted-foreground leading-tight mt-0.5">
                    Well structured and maintainable code.
                  </div>
                </div>
              </div>

              {/* Quality Dimensions progress list (Animate Width) */}
              <div className="space-y-3.5 border-t border-border/50 pt-3 text-[11px] font-medium text-foreground/80">
                <div className="space-y-1">
                  <div className="flex justify-between">
                    <span>Readability</span>
                    <span className="font-semibold">85</span>
                  </div>
                  <div className="h-1.5 w-full bg-secondary rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: '85%' }}
                      transition={{ duration: 1.0, ease: 'easeOut', delay: 0.6 }}
                      className="h-full bg-success rounded-full" 
                    />
                  </div>
                </div>
                <div className="space-y-1">
                  <div className="flex justify-between">
                    <span>Maintainability</span>
                    <span className="font-semibold">78</span>
                  </div>
                  <div className="h-1.5 w-full bg-secondary rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: '78%' }}
                      transition={{ duration: 1.0, ease: 'easeOut', delay: 0.75 }}
                      className="h-full bg-success rounded-full" 
                    />
                  </div>
                </div>
                <div className="space-y-1">
                  <div className="flex justify-between">
                    <span>Complexity</span>
                    <span className="font-semibold">82</span>
                  </div>
                  <div className="h-1.5 w-full bg-secondary rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: '82%' }}
                      transition={{ duration: 1.0, ease: 'easeOut', delay: 0.9 }}
                      className="h-full bg-success rounded-full" 
                    />
                  </div>
                </div>
              </div>
            </motion.div>
          </motion.div>

          {/* 3. Center Left: Top Insights Card (Dual-Nested Parallax + Float Loop) */}
          <motion.div 
            animate={shouldReduceMotion ? {} : { x: mousePos.x * 1.1, y: mousePos.y * 1.1 }}
            transition={{ type: 'spring', stiffness: 50, damping: 15 }}
            className="absolute left-0 md:left-2 bottom-[60px] w-[280px] z-10 text-left"
          >
            <motion.div
              animate={shouldReduceMotion ? {} : { y: [0, -10, 0], x: [0, -2, 0] }}
              transition={{ duration: 8, repeat: Infinity, ease: 'easeInOut' }}
              className="bg-card border border-border/80 shadow-xl rounded-xl p-5 glow-card-cyan transition-colors"
            >
              <div className="text-xs font-semibold text-foreground/70 mb-3.5 tracking-tight">Top Insights</div>
              <div className="space-y-3">
                <div className="flex items-start gap-2.5 text-[11px] leading-tight text-foreground/90 font-medium">
                  <CheckCircle2 className="w-4 h-4 text-success shrink-0 mt-0.5" />
                  <span>Well structured functions</span>
                </div>
                <div className="flex items-start gap-2.5 text-[11px] leading-tight text-foreground/90 font-medium border-t border-border/40 pt-2.5">
                  <AlertTriangle className="w-4 h-4 text-warning shrink-0 mt-0.5" />
                  <span>Consider reducing nesting depth</span>
                </div>
                <div className="flex items-start gap-2.5 text-[11px] leading-tight text-foreground/90 font-medium border-t border-border/40 pt-2.5">
                  <Info className="w-4 h-4 text-info shrink-0 mt-0.5" />
                  <span>Add docstrings to improve clarity</span>
                </div>
              </div>
            </motion.div>
          </motion.div>

          {/* 4. Bottom Right: Code Quality Over Time Card (Animate Sparkline Path) */}
          <motion.div 
            animate={shouldReduceMotion ? {} : { x: mousePos.x * 0.9, y: mousePos.y * 0.9 }}
            transition={{ type: 'spring', stiffness: 50, damping: 15 }}
            className="absolute right-2 md:right-8 bottom-[40px] w-[260px] z-10 text-left"
          >
            <motion.div
              animate={shouldReduceMotion ? {} : { y: [0, -6, 0], x: [0, 3, 0] }}
              transition={{ duration: 12, repeat: Infinity, ease: 'easeInOut' }}
              className="bg-card border border-border/80 shadow-xl rounded-xl p-4 glow-card-emerald transition-colors"
            >
              <div className="text-[10px] font-semibold text-muted-foreground uppercase tracking-wider mb-2">Code Quality Over Time</div>
              
              {/* Sparkline wave */}
              <div className="h-16 w-full relative flex items-end">
                <svg className="w-full h-full" viewBox="0 0 200 60" preserveAspectRatio="none">
                  {/* Background base spark line */}
                  <motion.path
                    d="M0,45 C30,48 60,30 90,35 C120,40 150,15 180,20 L200,10"
                    fill="none"
                    stroke="var(--success)"
                    strokeWidth="2"
                    strokeLinecap="round"
                    initial={{ pathLength: 0 }}
                    animate={{ pathLength: 1 }}
                    transition={{ duration: 1.6, ease: 'easeInOut', delay: 0.3 }}
                  />
                  
                  {/* Pulse overlay circle particle */}
                  {!shouldReduceMotion && (
                    <motion.circle
                      cx="180"
                      cy="20"
                      r="4.5"
                      fill="var(--success)"
                      stroke="white"
                      strokeWidth="1.5"
                      initial={{ scale: 0, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      transition={{ type: 'spring', stiffness: 200, delay: 1.8 }}
                    />
                  )}
                </svg>
              </div>
            </motion.div>
          </motion.div>

          {/* Stacked physical elements below/side (Beige Podium on Bottom Right) */}
          <div className="absolute right-[-4%] bottom-[5%] w-24 h-24 rounded-full bg-secondary/80 border border-border/45 pointer-events-none select-none z-[-1] hidden md:block" />
          <div className="absolute left-[-5%] bottom-[12%] w-16 h-16 rounded-lg bg-[#dedcd3]/60 dark:bg-card/40 border border-border/45 pointer-events-none rotate-12 z-[-1] hidden md:block" />
        </div>
      </main>

      {/* Footer bar containing Developer status & key icons */}
      <footer className="w-full border-t border-border/80 bg-card/30 backdrop-blur z-20 transition-colors duration-500">
        <div className="max-w-7xl mx-auto px-6 md:px-8 py-5 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="text-xs text-muted-foreground font-medium">
            Built for developers. Backed by engineering.
          </div>
          
          {/* Tag features row */}
          <div className="flex flex-wrap justify-center gap-6 text-xs font-semibold text-foreground/80">
            <span className="flex items-center gap-1.5">
              <Shield className="w-4 h-4 text-accent" />
              Static Analysis
            </span>
            <span className="flex items-center gap-1.5">
              <Activity className="w-4 h-4 text-accent" />
              Deep Insights
            </span>
            <span className="flex items-center gap-1.5">
              <Cpu className="w-4 h-4 text-accent" />
              Actionable Feedback
            </span>
            <span className="flex items-center gap-1.5">
              <Shield className="w-4 h-4 text-accent" />
              Private & Secure
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
}
