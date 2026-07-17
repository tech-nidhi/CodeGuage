import type { Metadata } from 'next';
import './globals.css';
import Providers from '@/components/providers';
import LayoutWrapper from '@/components/layout/layout-wrapper';

export const metadata: Metadata = {
  title: 'CodeGauge — Measure Engineering Quality Beyond Acceptance',
  description: 'Evaluate readability, maintainability, and complexity of your code. Measure interview-ready engineering quality, not just runtime correctness.',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `
              (function() {
                try {
                  var t = localStorage.getItem('theme');
                  if (t === 'dark' || (!t && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
                    document.documentElement.classList.add('dark');
                  } else {
                    document.documentElement.classList.remove('dark');
                  }
                } catch (e) {}
              })();
            `,
          }}
        />
      </head>
      <body className="h-full bg-background text-foreground font-sans antialiased overflow-hidden">
        <Providers>
          <LayoutWrapper>
            {children}
          </LayoutWrapper>
        </Providers>
      </body>
    </html>
  );
}
