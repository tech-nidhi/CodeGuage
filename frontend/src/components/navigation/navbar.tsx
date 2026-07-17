'use client';

import React from 'react';
import { usePathname } from 'next/navigation';
import { ChevronRight } from 'lucide-react';
import { ThemeToggle } from '@/components/theme-toggle';

export default function Navbar() {
  const pathname = usePathname();

  // Helper to construct breadcrumbs based on the route
  const getBreadcrumbs = () => {
    const parts = pathname.split('/').filter(Boolean);
    if (parts.length === 0) return [{ name: 'Home', href: '/' }];
    
    return parts.map((part, index) => {
      const href = '/' + parts.slice(0, index + 1).join('/');
      let name = part.charAt(0).toUpperCase() + part.slice(1);
      
      // Clean up dynamic IDs or sub-routes
      if (name.length > 20) {
        name = 'Report Details';
      }
      if (name === 'Analyze') {
        name = 'Workspace';
      }
      
      return { name, href };
    });
  };

  const breadcrumbs = getBreadcrumbs();

  return (
    <header className="h-16 border-b border-border bg-card/60 backdrop-blur px-6 flex items-center justify-between shrink-0 sticky top-0 z-30 transition-colors duration-300">
      <div className="flex items-center gap-1 text-sm font-sans">
        <span className="text-muted-foreground font-medium select-none">CodeGauge</span>
        {breadcrumbs.map((crumb, index) => (
          <React.Fragment key={crumb.href}>
            <ChevronRight className="w-3.5 h-3.5 text-muted-foreground/60 select-none shrink-0" />
            <span
              className={`font-medium ${
                index === breadcrumbs.length - 1
                  ? 'text-foreground font-semibold'
                  : 'text-muted-foreground hover:text-foreground transition-colors'
              }`}
            >
              {crumb.name}
            </span>
          </React.Fragment>
        ))}
      </div>
      
      <div className="flex items-center gap-3">
        <ThemeToggle />
      </div>
    </header>
  );
}
