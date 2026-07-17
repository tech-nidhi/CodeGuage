'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import {
  Play,
  History,
  FileCode,
  AlertCircle,
  Code,
  Loader2,
  CheckCircle2,
  XCircle,
  AlertTriangle
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import CodeEditor from '@/components/code-editor';
import { useCreateSubmission, useSubmission, useRecentSubmissions } from '@/hooks/use-submissions';
import { Badge } from '@/components/ui/badge';

// Premium Segmented Control Language Configuration
export interface LanguageConfig {
  id: string;
  name: string;
  extension: string;
  editorLanguage: string;
  status: 'Preview' | 'Beta' | 'Supported';
  placeholderCode: string;
}

export const LANGUAGES: LanguageConfig[] = [
  {
    id: 'python',
    name: 'Python',
    extension: 'py',
    editorLanguage: 'python',
    status: 'Supported',
    placeholderCode: `# CodeGauge Python Workspace
def analyze_quality(elements):
    # Write Python code here
    pass
`
  },
  {
    id: 'java',
    name: 'Java',
    extension: 'java',
    editorLanguage: 'java',
    status: 'Supported',
    placeholderCode: `// CodeGauge Java Workspace
public class Workspace {
    public static void main(String[] args) {
        // Write Java code here
    }
}
`
  },
  {
    id: 'cpp',
    name: 'C++',
    extension: 'cpp',
    editorLanguage: 'cpp',
    status: 'Preview',
    placeholderCode: `// CodeGauge C++ Workspace
#include <iostream>

int main() {
    // Write C++ code here
    return 0;
}
`
  }
];

const EXAMPLES: Record<string, {
  clean: { label: string; code: string };
  poor: { label: string; code: string };
  invalid: { label: string; code: string };
}> = {
  python: {
    clean: {
      label: 'Clean Code (Binary Search)',
      code: `def binary_search(elements: list[int], target: int) -> int:
    """
    Search for a target value within a sorted list of elements.
    Returns the index if found, otherwise -1.
    """
    if not elements:
        return -1

    low = 0
    high = len(elements) - 1

    while low <= high:
        mid = (low + high) // 2
        guess = elements[mid]

        if guess == target:
            return mid
        if guess > target:
            high = mid - 1
        else:
            low = mid + 1

    return -1
`,
    },
    poor: {
      label: 'Poor Style (Spaghetti Code)',
      code: `def process(x):
    # Bad name, nested structures, generic values
    d = []
    for i in range(len(x)):
        val = x[i]
        if val is not None:
            if len(val) > 0:
                for j in range(len(val)):
                    item = val[j]
                    if item > 10:
                        # Deep nesting depth
                        if item % 2 == 0:
                            temp = item * 2
                            d.append(temp)
                        else:
                            temp_odd = item + 5
                            d.append(temp_odd)
    # Average cohesion and naming violations
    return d
`,
    },
    invalid: {
      label: 'Invalid Syntax (Missing Colon)',
      code: `def calculate_average(numbers):
    total = 0
    for n in numbers
        total += n
    return total / len(numbers)
`,
    },
  },
  java: {
    clean: {
      label: 'Clean Code (Binary Search)',
      code: `public class SearchUtils {
    /**
     * Searches for a target value within a sorted array of integers.
     * Returns the index if found, otherwise -1.
     */
    public static int binarySearch(int[] elements, int target) {
        if (elements == null || elements.length == 0) {
            return -1;
        }

        int low = 0;
        int high = elements.length - 1;

        while (low <= high) {
            int mid = low + (high - low) / 2;
            int guess = elements[mid];

            if (guess == target) {
                return mid;
            }
            if (guess > target) {
                high = mid - 1;
            } else {
                low = mid + 1;
            }
        }

        return -1;
    }
}
`,
    },
    poor: {
      label: 'Poor Style (Deep Nesting)',
      code: `import java.util.*;

public class DataProcessor {
    public List<Integer> handle(List<List<Integer>> dataList) {
        List<Integer> resultList = new ArrayList<>();
        // Single character name, generic helper, redundant nesting
        for (int i = 0; i < dataList.size(); i++) {
            List<Integer> sub = dataList.get(i);
            if (sub != null) {
                if (sub.size() > 0) {
                    for (int j = 0; j < sub.size(); j++) {
                        Integer val = sub.get(j);
                        if (val > 10) {
                            if (val % 2 == 0) {
                                int doubled = val * 2;
                                resultList.add(doubled);
                            } else {
                                int offset = val + 5;
                                resultList.add(offset);
                            }
                        }
                    }
                }
            }
        }
        return resultList;
    }
}
`,
    },
    invalid: {
      label: 'Invalid Syntax (Missing Semicolons)',
      code: `public class BadSyntax {
    public void run() {
        int a = 10
        System.out.println("Hello World")
    }
}
`,
    },
  },
  cpp: {
    clean: {
      label: 'Clean Code (Binary Search)',
      code: `#include <vector>

/**
 * Searches for a target value within a sorted vector of integers.
 * Returns the index if found, otherwise -1.
 */
int binarySearch(const std::vector<int>& elements, int target) {
    if (elements.empty()) {
        return -1;
    }

    int low = 0;
    int high = elements.size() - 1;

    while (low <= high) {
        int mid = low + (high - low) / 2;
        int guess = elements[mid];

        if (guess == target) {
            return mid;
        }
        if (guess > target) {
            high = mid - 1;
        } else {
            low = mid + 1;
        }
    }

    return -1;
}
`,
    },
    poor: {
      label: 'Poor Style (Spaghetti C++)',
      code: `#include <vector>

std::vector<int> processData(const std::vector<std::vector<int>>& data) {
    std::vector<int> out;
    // Poor variables, no const check, deep indentation nesting
    for (int i = 0; i < data.size(); ++i) {
        if (!data[i].empty()) {
            for (int j = 0; j < data[i].size(); ++j) {
                int item = data[i][j];
                if (item > 10) {
                    if (item % 2 == 0) {
                        int val = item * 2;
                        out.push_back(val);
                    } else {
                        int odd_val = item + 5;
                        out.push_back(odd_val);
                    }
                }
            }
        }
    }
    return out;
}
`,
    },
    invalid: {
      label: 'Invalid Syntax (Unbalanced Braces)',
      code: `#include <iostream>

int main() {
    std::cout << "Missing closing bracket" << std::endl;
    if (true) {
        std::cout << "Oops";
    // Unbalanced curly braces causes parser failures
`,
    },
  },
};

export default function WorkspacePage() {
  const router = useRouter();
  const { history, refreshHistory } = useRecentSubmissions();
  const createMutation = useCreateSubmission();

  const [selectedLanguage, setSelectedLanguage] = useState('python');
  const [code, setCode] = useState('');
  const [activeSubmissionId, setActiveSubmissionId] = useState<string | undefined>(undefined);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  
  // History language filter state
  const [historyFilter, setHistoryFilter] = useState('all');

  const currentLangDetails = LANGUAGES.find((l) => l.id === selectedLanguage) || LANGUAGES[0];
  const selectedExamples = EXAMPLES[selectedLanguage] || EXAMPLES.python;

  // Initialize placeholder code on mount
  useEffect(() => {
    setCode(currentLangDetails.placeholderCode);
  }, []);

  // Monitor submission progress
  const { submission, status, results, isLoading: pollingLoading, isError, error } = useSubmission(activeSubmissionId);

  // Trigger analysis submission
  const handleAnalyze = async () => {
    setErrorMsg(null);
    try {
      const res = await createMutation.mutateAsync({ sourceCode: code, language: selectedLanguage });
      setActiveSubmissionId(res.submission_id);
    } catch (e: any) {
      setErrorMsg(e.message || 'Submission failed. Please check if backend is running.');
    }
  };

  // Handle successful polling redirection
  useEffect(() => {
    if (activeSubmissionId && status && status !== 'pending') {
      refreshHistory();
      const timer = setTimeout(() => {
        router.push(`/analyze/${activeSubmissionId}`);
      }, 1200);
      return () => clearTimeout(timer);
    }
  }, [status, activeSubmissionId, router, refreshHistory]);

  // Clean code editor when changing language & pre-populate placeholder
  const handleLanguageChange = (langId: string) => {
    setSelectedLanguage(langId);
    const newLang = LANGUAGES.find((l) => l.id === langId) || LANGUAGES[0];
    setCode(newLang.placeholderCode);
    setErrorMsg(null);
  };

  const isSubmitting = createMutation.isPending;
  const isAnalyzing = pollingLoading || status === 'pending';

  // Apply language filtering on recent submissions list
  const filteredHistory = historyFilter === 'all'
    ? history
    : history.filter((item) => item.language.toLowerCase() === historyFilter.toLowerCase());

  return (
    <div className="flex-1 flex flex-col p-6 md:p-8 space-y-6">
      
      {/* Workspace Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold font-sans tracking-tight text-foreground flex items-center gap-2">
            <Code className="w-6 h-6 text-accent" />
            Code Analysis Workspace
          </h2>
          <p className="text-muted-foreground text-xs mt-1">
            Write or paste code below to check AST-based quality attributes.
          </p>
        </div>

        {/* Redesigned Premium Segmented Control (Linear/Vercel Dark-Style Command menu) */}
        <div className="flex items-center gap-1 bg-slate-950 p-1 border border-slate-800 rounded-full shrink-0 select-none relative z-10 shadow-inner">
          {LANGUAGES.map((lang) => {
            const isActive = selectedLanguage === lang.id;
            return (
              <button
                key={lang.id}
                onClick={() => handleLanguageChange(lang.id)}
                className={`relative px-4 py-1.5 rounded-full text-xs font-mono font-medium transition-colors duration-200 flex items-center gap-1.5 cursor-pointer ${
                  isActive
                    ? 'text-slate-900 font-semibold'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {/* Active slider animation wrapper */}
                {isActive && (
                  <motion.div
                    layoutId="activeLanguage"
                    className="absolute inset-0 bg-accent rounded-full -z-10 shadow-sm"
                    transition={{ type: 'spring', stiffness: 380, damping: 30 }}
                  />
                )}
                <span>{lang.name}</span>
                {/* Premium tag status indicator */}
                <span className={`text-[8px] font-sans font-semibold tracking-wide uppercase px-1.5 py-0.2 rounded-full border ${
                  isActive
                    ? 'bg-slate-950/20 border-slate-900/10 text-slate-850'
                    : 'bg-slate-900/60 border-slate-800 text-slate-400'
                }`}>
                  {lang.status}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Grid Workspace */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-5 gap-6 min-h-[500px]">
        {/* Monaco Editor Workspace Panel (60%) */}
        <div className="lg:col-span-3 flex flex-col space-y-4">
          
          {/* Dynamic Examples Toolbar */}
          <div className="flex items-center justify-between border-b border-border/40 pb-2">
            <span className="text-xs text-muted-foreground font-mono">
              Language: <span className="text-accent font-semibold capitalize">{selectedLanguage}</span> ({currentLangDetails.extension})
            </span>
            <div className="flex items-center gap-2 text-xs">
              <span className="text-slate-500 font-mono">Examples:</span>
              <button
                onClick={() => setCode(selectedExamples.clean.code)}
                className="px-2.5 py-1 rounded bg-white dark:bg-card border border-border/80 hover:border-accent/40 text-slate-700 dark:text-foreground/90 hover:text-accent transition-all font-mono text-[11px] cursor-pointer"
              >
                Clean
              </button>
              <button
                onClick={() => setCode(selectedExamples.poor.code)}
                className="px-2.5 py-1 rounded bg-white dark:bg-card border border-border/80 hover:border-accent/40 text-slate-700 dark:text-foreground/90 hover:text-accent transition-all font-mono text-[11px] cursor-pointer"
              >
                Poor Style
              </button>
              <button
                onClick={() => setCode(selectedExamples.invalid.code)}
                className="px-2.5 py-1 rounded bg-white dark:bg-card border border-border/80 hover:border-accent/40 text-slate-700 dark:text-foreground/90 hover:text-accent transition-all font-mono text-[11px] cursor-pointer"
              >
                Invalid Syntax
              </button>
            </div>
          </div>

          <div className="flex-1 min-h-[400px]">
            <CodeEditor
              value={code}
              onChange={(val) => setCode(val)}
              language={selectedLanguage}
              readOnly={isSubmitting || isAnalyzing}
            />
          </div>

          {/* Trigger Panel */}
          <div className="flex items-center justify-between bg-card p-4 border border-border rounded-lg shadow-sm">
            <span className="text-xs text-muted-foreground font-mono">
              Status: <span className="text-accent font-semibold uppercase tracking-wide text-[10px]">{currentLangDetails.status}</span>
              {selectedLanguage === 'python' ? (
                <span className="text-muted-foreground ml-2">(Production AST grading active)</span>
              ) : (
                <span className="text-muted-foreground ml-2">(AST syntax parser active)</span>
              )}
            </span>
            <Button
              onClick={handleAnalyze}
              disabled={isSubmitting || isAnalyzing || code.trim().length === 0}
              className="flex items-center gap-2 px-6"
            >
              {isSubmitting || isAnalyzing ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4" />
                  <span>Analyze Code</span>
                </>
              )}
            </Button>
          </div>

          {/* Error banner */}
          {(errorMsg || isError) && (
            <div className="flex items-start gap-2.5 bg-rose-500/10 border border-rose-500/20 text-rose-400 p-3.5 rounded-lg text-xs font-mono">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold block mb-0.5">Analysis Failed</span>
                <span>{errorMsg || error?.message || 'Unexpected server connection failure.'}</span>
              </div>
            </div>
          )}
        </div>

        {/* Submissions & Status Sidebar Panel (40%) */}
        <div className="lg:col-span-2 flex flex-col gap-6">
          {/* Active Job Progression Card */}
          {(isSubmitting || isAnalyzing || activeSubmissionId) && (
            <Card className="border-accent/30 bg-accent/5 glow-card-indigo">
              <CardHeader className="pb-3 border-b border-border/40">
                <CardTitle className="text-sm font-semibold flex items-center gap-2">
                  <span className="flex h-2 w-2 relative">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-accent"></span>
                  </span>
                  Active Submission
                </CardTitle>
              </CardHeader>
              <CardContent className="pt-4 space-y-4">
                <div className="flex items-center justify-between text-xs font-mono text-muted-foreground">
                  <span>Job ID:</span>
                  <span className="text-foreground select-all">{activeSubmissionId}</span>
                </div>

                {/* Progress bar progression */}
                <div className="space-y-2">
                  <div className="flex justify-between text-xs font-mono">
                    <span className="text-muted-foreground">Pipeline Stage:</span>
                    <span className="text-accent font-semibold">
                      {isSubmitting
                        ? 'Creating submission...'
                        : status === 'pending'
                        ? 'Running AST Analyzers...'
                        : status === 'completed'
                        ? 'Aggregation successful!'
                        : status === 'failed'
                        ? 'Parsing error flagged!'
                        : 'Fetching status...'}
                    </span>
                  </div>

                  <div className="h-1.5 w-full bg-secondary rounded-full overflow-hidden border border-border">
                    <div
                      className={`h-full transition-all duration-500 ${
                        status === 'completed'
                          ? 'bg-accent w-full'
                          : status === 'failed'
                          ? 'bg-destructive w-full'
                          : isSubmitting
                          ? 'bg-accent/40 w-1/4 animate-pulse'
                          : 'bg-accent w-3/4 animate-pulse'
                      }`}
                    />
                  </div>
                </div>

                {/* Redirect note */}
                {status && status !== 'pending' && (
                  <div
                    className={`text-xs p-3 rounded flex items-center gap-2 ${
                      status === 'completed'
                        ? 'bg-success/10 text-success border border-success/20'
                        : 'bg-destructive/10 text-destructive border border-destructive/20'
                    }`}
                  >
                    {status === 'completed' ? (
                      <CheckCircle2 className="w-4 h-4" />
                    ) : (
                      <XCircle className="w-4 h-4" />
                    )}
                    <span>
                      {status === 'completed'
                        ? 'Analysis complete! Loading quality scorecard...'
                        : 'Compilation / Syntax error found. Redirecting to reports...'}
                    </span>
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Submission History Card (With Language Filter) */}
          <Card className="flex-1 flex flex-col min-h-[300px]">
            <CardHeader className="pb-3 border-b border-border/40 shrink-0">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <CardTitle className="text-sm font-semibold flex items-center gap-2 text-foreground">
                  <History className="w-4 h-4 text-muted-foreground" />
                  Recent Submissions
                </CardTitle>
                
                {/* Language Dropdown Filter */}
                <select
                  value={historyFilter}
                  onChange={(e) => setHistoryFilter(e.target.value)}
                  className="text-[10px] font-mono border border-border bg-card text-muted-foreground rounded px-2 py-0.5 focus:outline-none focus:ring-1 focus:ring-accent cursor-pointer"
                >
                  <option value="all">All Languages</option>
                  <option value="python">Python</option>
                  <option value="java">Java</option>
                  <option value="cpp">C++</option>
                </select>
              </div>
            </CardHeader>
            <CardContent className="flex-1 overflow-y-auto pt-4 pr-2 space-y-2">
              {filteredHistory.length === 0 ? (
                <div className="text-center py-12 text-muted-foreground text-xs flex flex-col items-center justify-center gap-2">
                  <FileCode className="w-8 h-8 text-slate-300" />
                  <span>No submissions found for this filter.</span>
                  <span className="text-[10px] text-slate-400 block">
                    Your code analysis runs will populate here.
                  </span>
                </div>
              ) : (
                filteredHistory.map((item) => (
                  <div
                     key={item.id}
                     onClick={() => router.push(`/analyze/${item.id}`)}
                     className="group border border-border bg-card hover:bg-secondary/40 hover:border-accent/40 p-3 rounded-lg text-xs transition-all duration-200 cursor-pointer flex justify-between items-center shadow-sm"
                  >
                    <div className="space-y-1.5 max-w-[70%]">
                      <div className="flex items-center gap-1.5">
                        <span className="font-mono text-foreground/90 font-medium truncate">
                          {item.id.slice(0, 8)}...
                        </span>
                        <Badge variant="outline" className="px-1 py-0 text-[9px] font-mono capitalize text-accent bg-accent/5 border-accent/20">
                          {item.language}
                        </Badge>
                      </div>
                      <p className="text-[10px] text-muted-foreground font-mono truncate">
                        {item.codeSnippet || 'def code()...'}
                      </p>
                    </div>

                    <div className="text-right">
                      {item.status === 'pending' ? (
                        <span className="inline-block w-2.5 h-2.5 rounded-full bg-accent animate-pulse" />
                      ) : item.status === 'failed' ? (
                        <Badge variant="destructive" className="px-1 text-[9px] font-mono font-semibold">
                          ERR
                        </Badge>
                      ) : (
                        <div className="space-y-0.5">
                          <span className="text-foreground font-bold font-mono text-sm">
                            {item.score !== undefined ? Math.round(item.score) : '—'}
                          </span>
                          <span className="text-[9px] text-muted-foreground block uppercase font-bold tracking-wide">
                            Score
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
