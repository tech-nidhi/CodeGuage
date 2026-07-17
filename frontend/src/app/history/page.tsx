'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import {
  History as HistoryIcon,
  Search,
  ChevronLeft,
  ChevronRight,
  Clock,
  FileCode,
  Edit2,
  Trash2
} from 'lucide-react';
import { useRecentSubmissions } from '@/hooks/use-submissions';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import Navbar from '@/components/navigation/navbar';
import { saveLocalHistory } from '@/lib/api';
import { RenameModal } from '@/components/common/rename-modal';

const ITEMS_PER_PAGE = 8;

// Helper to get inferred name or fallback name
function getInferredName(item: any) {
  if (item.displayName && item.displayName.trim() !== '') {
    return item.displayName;
  }
  
  if (item.fullCode) {
    const code = item.fullCode;
    // Look for class definitions
    const classMatch = code.match(/\bclass\s+([a-zA-Z_][a-zA-Z0-9_]*)/);
    if (classMatch) return classMatch[1];
    
    // Look for function definitions
    if (item.language === 'python') {
      const defMatch = code.match(/\bdef\s+([a-zA-Z_][a-zA-Z0-9_]*)/);
      if (defMatch) return defMatch[1];
    } else {
      const funcMatch = code.match(/\b[a-zA-Z_][a-zA-Z0-9_<>\s]*\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^)]*\)\s*\{/);
      if (funcMatch) return funcMatch[1];
    }
  }

  const capLang = item.language.charAt(0).toUpperCase() + item.language.slice(1);
  return `${capLang} Submission`;
}

export default function HistoryPage() {
  const { history, refreshHistory } = useRecentSubmissions();
  
  // Search & Filter State
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedLang, setSelectedLang] = useState<string>('all');
  const [selectedStatus, setSelectedStatus] = useState<string>('all');
  const [currentPage, setCurrentPage] = useState(1);

  // Rename modal states
  const [renameId, setRenameId] = useState<string | null>(null);
  const [renameCurrentName, setRenameCurrentName] = useState<string>('');

  // Clear single submission from history
  const handleDelete = (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    e.preventDefault();
    if (confirm('Are you sure you want to remove this scan from your history?')) {
      const updated = history.filter(item => item.id !== id);
      saveLocalHistory(updated);
      refreshHistory();
    }
  };

  // Filter local history
  const filteredHistory = history.filter((item) => {
    const inferred = getInferredName(item);
    const matchesSearch =
      inferred.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.id.toLowerCase().includes(searchTerm.toLowerCase());
      
    const matchesLang = selectedLang === 'all' || item.language.toLowerCase() === selectedLang.toLowerCase();
    
    const matchesStatus =
      selectedStatus === 'all' ||
      (selectedStatus === 'completed' && item.status === 'completed') ||
      (selectedStatus === 'failed' && item.status === 'failed') ||
      (selectedStatus === 'pending' && item.status === 'pending');

    return matchesSearch && matchesLang && matchesStatus;
  });

  // Pagination calculation
  const totalPages = Math.max(1, Math.ceil(filteredHistory.length / ITEMS_PER_PAGE));
  const indexOfLastItem = currentPage * ITEMS_PER_PAGE;
  const indexOfFirstItem = indexOfLastItem - ITEMS_PER_PAGE;
  const currentItems = filteredHistory.slice(indexOfFirstItem, indexOfLastItem);

  const handlePrevPage = () => {
    setCurrentPage(prev => Math.max(1, prev - 1));
  };

  const handleNextPage = () => {
    setCurrentPage(prev => Math.min(totalPages, prev + 1));
  };

  const triggerRename = (id: string, name: string, e: React.MouseEvent) => {
    e.stopPropagation();
    e.preventDefault();
    setRenameId(id);
    setRenameCurrentName(name);
  };

  const handleRenameSuccess = () => {
    refreshHistory();
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Navbar />

      <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6 select-none font-sans">
        
        {/* Title Block */}
        <div className="text-left">
          <h1 className="text-2xl font-bold tracking-tight text-foreground flex items-center gap-2">
            <HistoryIcon className="w-6 h-6 text-accent" />
            <span>Analysis History</span>
          </h1>
          <p className="text-muted-foreground text-sm mt-1">
            Browse and search your past static checks and quality reports.
          </p>
        </div>

        {/* Filter Toolbar */}
        <div className="bg-card border border-border/80 rounded-xl p-4 flex flex-col md:flex-row items-center gap-4 transition-colors">
          
          {/* Search Input */}
          <div className="relative w-full md:w-80">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
            <input
              type="text"
              placeholder="Search by name or ID..."
              value={searchTerm}
              onChange={(e) => {
                setSearchTerm(e.target.value);
                setCurrentPage(1);
              }}
              className="w-full h-9 pl-9 pr-4 rounded-lg border border-border bg-background text-sm text-foreground placeholder:text-muted-foreground/60 focus:outline-none focus:ring-1 focus:ring-accent"
            />
          </div>

          <div className="flex flex-wrap items-center gap-3 w-full md:w-auto md:ml-auto">
            {/* Language filter selector */}
            <div className="flex items-center gap-1.5 bg-secondary/30 p-0.5 rounded-lg border border-border">
              {['all', 'python', 'java', 'cpp'].map((lang) => (
                <button
                  key={lang}
                  onClick={() => {
                    setSelectedLang(lang);
                    setCurrentPage(1);
                  }}
                  className={`px-3 py-1 rounded-md text-xs font-semibold uppercase tracking-wide cursor-pointer transition-colors ${
                    selectedLang === lang
                      ? 'bg-card text-accent shadow-sm border border-border/50'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  {lang === 'all' ? 'All Langs' : lang}
                </button>
              ))}
            </div>

            {/* Status filter selector */}
            <div className="flex items-center gap-1.5 bg-secondary/30 p-0.5 rounded-lg border border-border">
              {['all', 'completed', 'failed', 'pending'].map((status) => (
                <button
                  key={status}
                  onClick={() => {
                    setSelectedStatus(status);
                    setCurrentPage(1);
                  }}
                  className={`px-3 py-1 rounded-md text-xs font-semibold capitalize cursor-pointer transition-colors ${
                    selectedStatus === status
                      ? 'bg-card text-accent shadow-sm border border-border/50'
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  {status === 'all' ? 'All Status' : status}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Submissions List Grid */}
        <div className="bg-card border border-border/80 rounded-xl overflow-hidden shadow-sm transition-colors">
          
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-border bg-secondary/20 font-semibold text-muted-foreground/80 text-xs uppercase tracking-wider select-none">
                  <th className="py-3.5 px-6">Display Name</th>
                  <th className="py-3.5 px-6">ID</th>
                  <th className="py-3.5 px-6">Language</th>
                  <th className="py-3.5 px-6">Time</th>
                  <th className="py-3.5 px-6">Score</th>
                  <th className="py-3.5 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {currentItems.length > 0 ? (
                  currentItems.map((item) => {
                    const inferredName = getInferredName(item);
                    return (
                      <tr
                        key={item.id}
                        className="hover:bg-secondary/25 transition-all group cursor-pointer"
                      >
                        <td className="py-4 px-6 font-medium">
                          <Link href={`/analyze/${item.id}`} className="flex items-center min-w-0">
                            <FileCode className="w-4 h-4 text-muted-foreground shrink-0" />
                            <div className="ml-3 min-w-0 text-left flex items-center gap-2">
                              <span className="text-xs font-bold text-foreground block truncate max-w-[200px]" title={inferredName}>
                                {inferredName}
                              </span>
                              <button
                                onClick={(e) => triggerRename(item.id, inferredName, e)}
                                className="opacity-0 group-hover:opacity-100 flex items-center gap-1 text-[10px] text-accent font-semibold px-2 py-0.5 rounded hover:bg-secondary border border-transparent hover:border-border transition-all cursor-pointer"
                                title="Rename workspace display name"
                              >
                                <Edit2 className="w-2.5 h-2.5" />
                                <span>✏ Rename</span>
                              </button>
                            </div>
                          </Link>
                        </td>
                        <td className="py-4 px-6 font-mono text-[10px] text-muted-foreground/70">
                          {item.id.slice(0, 8)}...
                        </td>
                        <td className="py-4 px-6">
                          <Badge variant="outline" className="px-1.5 py-0 text-[10px] uppercase font-mono tracking-wider">
                            {item.language}
                          </Badge>
                        </td>
                        <td className="py-4 px-6 text-xs text-muted-foreground/90 font-medium">
                          <div className="flex items-center gap-1.5">
                            <Clock className="w-3.5 h-3.5" />
                            <span>
                              {new Date(item.submittedAt).toLocaleDateString(undefined, {
                                month: 'short',
                                day: 'numeric',
                                hour: '2-digit',
                                minute: '2-digit'
                              })}
                            </span>
                          </div>
                        </td>
                        <td className="py-4 px-6">
                          {item.status === 'completed' && item.score !== undefined ? (
                            <div className="flex items-center gap-2">
                              <span className="w-7 h-7 rounded-full bg-success/15 text-success flex items-center justify-center text-xs font-bold">
                                {item.score}
                              </span>
                            </div>
                          ) : item.status === 'failed' ? (
                            <Badge variant="destructive" className="px-1.5 py-0 text-[10px]">
                              Failed
                            </Badge>
                          ) : (
                            <div className="flex items-center gap-2">
                              <span className="flex h-2 w-2 relative shrink-0">
                                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-slate-400 opacity-75"></span>
                                <span className="relative inline-flex rounded-full h-2 w-2 bg-slate-400"></span>
                              </span>
                            </div>
                          )}
                        </td>
                        <td className="py-4 px-6 text-right">
                          <div className="flex items-center justify-end gap-3">
                            <Link href={`/analyze/${item.id}`}>
                              <Button variant="ghost" size="sm" className="h-7 text-xs font-semibold cursor-pointer">
                                View Report
                              </Button>
                            </Link>
                            <button
                              onClick={(e) => handleDelete(item.id, e)}
                              className="text-muted-foreground hover:text-destructive p-1 rounded-md hover:bg-secondary cursor-pointer shrink-0 transition-colors"
                              title="Delete from history"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })
                ) : (
                  <tr>
                    <td colSpan={6} className="py-12 text-center text-muted-foreground text-xs font-medium">
                      No matching historical records found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination Controls */}
          {totalPages > 1 && (
            <div className="border-t border-border px-6 py-4 flex items-center justify-between font-sans">
              <span className="text-xs text-muted-foreground font-semibold">
                Showing {indexOfFirstItem + 1} - {Math.min(indexOfLastItem, filteredHistory.length)} of {filteredHistory.length} items
              </span>
              <div className="flex items-center gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handlePrevPage}
                  disabled={currentPage === 1}
                  className="h-8 px-2.5 cursor-pointer"
                >
                  <ChevronLeft className="w-4 h-4" />
                </Button>
                <span className="text-xs font-semibold text-foreground px-2">
                  {currentPage} of {totalPages}
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleNextPage}
                  disabled={currentPage === totalPages}
                  className="h-8 px-2.5 cursor-pointer"
                >
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </div>
            </div>
          )}

        </div>

      </main>

      {/* Rename Modal Portal */}
      <RenameModal
        isOpen={renameId !== null}
        onClose={() => setRenameId(null)}
        submissionId={renameId || ''}
        currentName={renameCurrentName}
        onRenameSuccess={handleRenameSuccess}
      />
    </div>
  );
}
