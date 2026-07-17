'use client';

import React from 'react';
import { usePathname } from 'next/navigation';
import Sidebar from '@/components/layout/sidebar';

export default function LayoutWrapper({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isEntryway = pathname === '/' || pathname === '/login' || pathname === '/signup';

  if (isEntryway) {
    return (
      <div className="flex-1 flex flex-col h-screen overflow-y-auto relative bg-background transition-colors duration-300">
        {/* Premium background decorative glows (Warm Sage & Neutral Beiges) */}
        <div className="absolute top-[-10%] right-[-5%] w-[700px] h-[700px] bg-accent/8 rounded-full blur-[140px] pointer-events-none" />
        <div className="absolute bottom-[-10%] left-[-10%] w-[600px] h-[600px] bg-secondary/40 rounded-full blur-[150px] pointer-events-none" />
        
        <div className="relative z-10 flex-1 flex flex-col">
          {children}
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-background text-foreground transition-colors duration-300">
      {/* Show active sidebar for dashboard, workspace, reports, history, settings */}
      <Sidebar />
      
      {/* Content wrapper */}
      <div className="flex-1 flex flex-col min-w-0 h-full overflow-y-auto relative bg-background transition-colors duration-300">
        {/* Premium background decorative glows */}
        <div className="absolute top-[-10%] right-[-5%] w-[600px] h-[600px] bg-accent/6 rounded-full blur-[120px] pointer-events-none" />
        <div className="absolute bottom-[-10%] left-[-10%] w-[500px] h-[500px] bg-secondary/30 rounded-full blur-[130px] pointer-events-none" />
        
        <div className="relative z-10 flex-1 flex flex-col">
          {children}
        </div>
      </div>
    </div>
  );
}
