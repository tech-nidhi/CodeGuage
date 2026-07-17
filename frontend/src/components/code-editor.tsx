'use client';

import React, { useRef, useEffect } from 'react';
import Editor, { Monaco } from '@monaco-editor/react';

interface CodeEditorProps {
  value: string;
  onChange?: (val: string) => void;
  language?: string;
  readOnly?: boolean;
  highlightLine?: number | null;
}

export default function CodeEditor({
  value,
  onChange,
  language = 'python',
  readOnly = false,
  highlightLine = null,
}: CodeEditorProps) {
  const editorRef = useRef<any>(null);
  const monacoRef = useRef<Monaco | null>(null);

  // Focus and scroll to line when highlightLine changes
  useEffect(() => {
    if (editorRef.current && highlightLine !== null && highlightLine > 0) {
      const editor = editorRef.current;
      
      // Reveal the line in the center of the viewport
      editor.revealLineInCenter(highlightLine);
      
      // Place cursor at the start of that line
      editor.setPosition({ lineNumber: highlightLine, column: 1 });
      
      // Focus the editor
      editor.focus();

      // Highlight the line briefly or add decorations (optional premium touch)
      const decorations = editor.deltaDecorations(
        [],
        [
          {
            range: {
              startLineNumber: highlightLine,
              startColumn: 1,
              endLineNumber: highlightLine,
              endColumn: 1,
            },
            options: {
              isWholeLine: true,
              className: 'bg-indigo-500/20 border-l-2 border-indigo-500',
            },
          },
        ]
      );

      // Clear decorations after a delay (e.g., 2 seconds) so it doesn't stay highlighted forever
      const timer = setTimeout(() => {
        if (editorRef.current) {
          editorRef.current.deltaDecorations(decorations, []);
        }
      }, 2500);

      return () => clearTimeout(timer);
    }
  }, [highlightLine]);

  const handleEditorDidMount = (editor: any, monaco: Monaco) => {
    editorRef.current = editor;
    monacoRef.current = monaco;

    // Custom editor configuration settings
    editor.updateOptions({
      minimap: { enabled: false },
      fontSize: 14,
      fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
      lineNumbersMinChars: 3,
      padding: { top: 12, bottom: 12 },
      cursorBlinking: 'smooth',
      cursorSmoothCaretAnimation: 'on',
      smoothScrolling: true,
      readOnly,
      renderLineHighlight: 'all',
      scrollbar: {
        verticalScrollbarSize: 8,
        horizontalScrollbarSize: 8,
      },
    });

    // If highlightLine was already set before mount
    if (highlightLine) {
      setTimeout(() => {
        editor.revealLineInCenter(highlightLine);
        editor.setPosition({ lineNumber: highlightLine, column: 1 });
        editor.focus();
      }, 200);
    }
  };

  return (
    <div className="w-full h-full min-h-[300px] border border-border rounded-lg overflow-hidden bg-slate-950 flex flex-col">
      {/* Editor Header Bar */}
      <div className="h-10 border-b border-border bg-slate-900/80 px-4 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-rose-500/80" />
          <span className="w-3 h-3 rounded-full bg-amber-500/80" />
          <span className="w-3 h-3 rounded-full bg-emerald-500/80" />
          <span className="text-xs text-slate-400 font-mono ml-2">
            workspace.{language === 'python' ? 'py' : language === 'cpp' ? 'cpp' : language === 'java' ? 'java' : language}
          </span>
        </div>
        <div className="text-[10px] uppercase font-mono tracking-wider text-slate-500 font-bold bg-slate-950 px-2 py-0.5 rounded border border-border/40">
          {readOnly ? 'Read Only' : 'Writable'}
        </div>
      </div>

      {/* Actual Monaco Editor Instance */}
      <div className="flex-1 min-h-0 relative">
        <Editor
          height="100%"
          language={language}
          theme="vs-dark"
          value={value}
          onChange={(val) => onChange?.(val || '')}
          onMount={handleEditorDidMount}
          loading={
            <div className="absolute inset-0 bg-slate-950 flex items-center justify-center text-sm font-mono text-slate-400">
              <span className="animate-pulse">Loading Monaco IDE...</span>
            </div>
          }
        />
      </div>
    </div>
  );
}
