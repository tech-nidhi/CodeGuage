'use client';

import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Loader2, Sparkles, User, GraduationCap } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface Message {
  role: 'user' | 'model';
  content: string;
}

interface AICoachProps {
  submissionId: string;
}

const SUGGESTED_QUESTIONS = [
  "Explain my score",
  "What should I improve first?",
  "Would Google accept this implementation?",
  "Generate a refactoring plan",
  "Teach me why this is a code smell"
];

export function AICoach({ submissionId }: AICoachProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Streaming effect hook
  const [activeStreamingText, setActiveStreamingText] = useState<string | null>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, activeStreamingText]);

  // Premium Markdown / Format Parser
  const renderAIResponse = (text: string): React.ReactNode => {
    if (!text) return null;

    // Helper to highlight inline backticks `code` and bold **text**
    const formatInline = (str: string) => {
      const parts = str.split(/(\*\*.*?\*\*|`.*?`)/);
      return parts.map((part, i) => {
        if (part.startsWith('**') && part.endsWith('**')) {
          return <strong key={i} className="font-bold text-foreground">{part.slice(2, -2)}</strong>;
        }
        if (part.startsWith('`') && part.endsWith('`')) {
          return (
            <code key={i} className="px-1 py-0.5 mx-0.5 rounded bg-muted/60 text-accent font-mono text-[10px] border border-border/30">
              {part.slice(1, -1)}
            </code>
          );
        }
        return part;
      });
    };

    // Handle code blocks (```lang code ```)
    const blocks = text.split(/```(\w*)\n([\s\S]*?)```/);
    if (blocks.length > 1) {
      return blocks.map((block, index) => {
        // Code block content
        if (index % 3 === 2) {
          const lang = blocks[index - 1] || 'code';
          return (
            <div key={index} className="my-3 rounded-lg overflow-hidden border border-border/60 bg-[#0c1222] text-left text-xs font-mono">
              <div className="bg-[#0e1628]/80 px-3 py-1.5 border-b border-slate-800 text-[10px] text-slate-500 uppercase tracking-wider flex justify-between select-none">
                <span>{lang}</span>
              </div>
              <pre className="p-3 overflow-x-auto text-slate-300 leading-relaxed select-all">
                <code>{block}</code>
              </pre>
            </div>
          );
        }
        // General text
        if (index % 3 === 1) return null; // handled by the content block
        
        return renderAIResponse(block);
      });
    }

    // Split by headers
    const parts = text.split(/(?=\n# |^# )/);
    return parts.map((part, idx) => {
      const trimmed = part.trim();
      if (!trimmed) return null;

      if (trimmed.startsWith('# ')) {
        const lineEnd = trimmed.indexOf('\n');
        const title = lineEnd !== -1 ? trimmed.slice(2, lineEnd).trim() : trimmed.slice(2).trim();
        const content = lineEnd !== -1 ? trimmed.slice(lineEnd).trim() : '';

        const lines = content.split('\n').map((line, lIdx) => {
          const lTrim = line.trim();
          if (lTrim.startsWith('- ') || lTrim.startsWith('* ')) {
            return (
              <li key={lIdx} className="ml-4 list-disc mb-1 pl-1 text-[11px] leading-relaxed text-muted-foreground">
                {formatInline(lTrim.slice(2))}
              </li>
            );
          }
          if (lTrim.match(/^\d+\.\s/)) {
            const numContent = lTrim.replace(/^\d+\.\s/, '');
            return (
              <li key={lIdx} className="ml-4 list-decimal mb-1 pl-1 text-[11px] leading-relaxed text-muted-foreground">
                {formatInline(numContent)}
              </li>
            );
          }
          return line.trim() ? (
            <p key={lIdx} className="mb-2 text-[11px] leading-relaxed text-muted-foreground/90">
              {formatInline(line)}
            </p>
          ) : null;
        });

        return (
          <div key={idx} className="mb-5 text-left">
            <h3 className="text-xs font-semibold text-foreground uppercase tracking-wider mb-2 font-mono flex items-center gap-1.5 select-none">
              <span className="w-1.5 h-1.5 rounded-full bg-accent" />
              {title}
            </h3>
            <div className="pl-3 border-l border-accent/20 space-y-1">
              {lines}
            </div>
          </div>
        );
      }

      return (
        <div key={idx} className="text-left space-y-2">
          {trimmed.split('\n').map((line, lIdx) => (
            <p key={lIdx} className="text-[11px] leading-relaxed text-muted-foreground">
              {formatInline(line)}
            </p>
          ))}
        </div>
      );
    });
  };

  const handleSend = async (questionText: string) => {
    if (!questionText.trim() || isLoading) return;

    setInput('');
    setIsLoading(true);
    setActiveStreamingText(null);

    // Append user message
    const userMsg: Message = { role: 'user', content: questionText };
    const updatedMessages = [...messages, userMsg];
    setMessages(updatedMessages);

    try {
      // Map previous history format for the API request
      const apiHistory = messages.map((m) => ({
        role: m.role,
        content: m.content
      }));

      const res = await fetch('/v1/ai/review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          submission_id: submissionId,
          user_question: questionText,
          conversation_history: apiHistory
        })
      });

      const json = await res.json();
      if (json.success && json.data) {
        const fullAnswer = json.data.answer;
        
        // Premium letter-by-letter streaming simulation
        let currentText = '';
        let charIndex = 0;
        const chunkSize = 4; // Type 4 characters at a time for elegant fluid speed
        
        const timer = setInterval(() => {
          if (charIndex < fullAnswer.length) {
            currentText += fullAnswer.slice(charIndex, charIndex + chunkSize);
            charIndex += chunkSize;
            setActiveStreamingText(currentText);
          } else {
            clearInterval(timer);
            setMessages((prev) => [...prev, { role: 'model', content: fullAnswer }]);
            setActiveStreamingText(null);
            setIsLoading(false);
          }
        }, 12);
      } else {
        const errorMsg = json.error?.message || 'An error occurred while compiling advice.';
        setMessages((prev) => [
          ...prev,
          { role: 'model', content: `# Overall Assessment\nReview failed.\n\n### Next Steps\n${errorMsg}` }
        ]);
        setIsLoading(false);
      }
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        { role: 'model', content: `# Overall Assessment\nNetwork connection error.\n\n### Next Steps\nFailed to reach the AI Coach. Please make sure the backend is active.` }
      ]);
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-card rounded-xl border border-border/80 overflow-hidden text-left relative">
      
      {/* Sidebar Header */}
      <div className="px-4 py-3.5 border-b border-border/40 bg-secondary/20 flex items-center justify-between shrink-0 select-none">
        <div className="flex items-center gap-2">
          <GraduationCap className="w-4 h-4 text-accent" />
          <span className="text-xs font-semibold text-foreground uppercase tracking-wider font-mono">
            AI Engineering Coach
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse" />
          <span className="text-[10px] text-muted-foreground font-mono">Mentor Online</span>
        </div>
      </div>

      {/* Chat Messages Body */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 pr-2">
        {messages.length === 0 && !activeStreamingText && !isLoading && (
          <div className="h-full flex flex-col items-center justify-center text-center p-6 space-y-4 my-auto min-h-[300px]">
            <div className="w-10 h-10 rounded-lg bg-accent/10 flex items-center justify-center text-accent select-none">
              <Sparkles className="w-5.5 h-5.5" />
            </div>
            <div className="space-y-1">
              <h4 className="text-xs font-semibold text-foreground tracking-tight select-none">Welcome to your AI Coach</h4>
              <p className="text-[10px] text-muted-foreground max-w-xs leading-relaxed select-none">
                Ask specific questions about your CodeGauge analysis report to receive refactoring guides and code improvements.
              </p>
            </div>
            
            {/* Suggested prompts buttons */}
            <div className="w-full space-y-2 pt-2 select-none">
              <span className="text-[9px] font-semibold text-muted-foreground uppercase tracking-widest block mb-1">
                Suggested Prompts
              </span>
              <div className="flex flex-col gap-2">
                {SUGGESTED_QUESTIONS.map((q) => (
                  <button
                    key={q}
                    onClick={() => handleSend(q)}
                    className="text-[10px] text-left px-3 py-2 rounded-lg bg-secondary/50 border border-border/40 hover:bg-secondary hover:border-border text-foreground/80 hover:text-foreground font-medium transition-all cursor-pointer"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Message Bubbles */}
        <AnimatePresence initial={false}>
          {messages.map((msg, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`flex gap-3 max-w-[92%] ${msg.role === 'user' ? 'ml-auto flex-row-reverse' : 'mr-auto'}`}
            >
              <div className={`w-6 h-6 rounded-full shrink-0 flex items-center justify-center select-none text-[10px] ${
                msg.role === 'user' 
                  ? 'bg-accent/15 text-accent border border-accent/25' 
                  : 'bg-primary text-primary-foreground shadow-sm'
              }`}>
                {msg.role === 'user' ? <User className="w-3.5 h-3.5" /> : <GraduationCap className="w-3.5 h-3.5" />}
              </div>
              <div className={`p-3.5 rounded-xl border text-[11px] leading-relaxed ${
                msg.role === 'user'
                  ? 'bg-accent/5 border-accent/20 text-foreground'
                  : 'bg-card border-border/80 text-foreground'
              }`}>
                {msg.role === 'user' ? (
                  <p className="text-left whitespace-pre-wrap">{msg.content}</p>
                ) : (
                  renderAIResponse(msg.content)
                )}
              </div>
            </motion.div>
          ))}

          {/* Active Streaming Text */}
          {activeStreamingText && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex gap-3 max-w-[92%] mr-auto"
            >
              <div className="w-6 h-6 rounded-full shrink-0 flex items-center justify-center bg-primary text-primary-foreground shadow-sm select-none">
                <GraduationCap className="w-3.5 h-3.5" />
              </div>
              <div className="p-3.5 rounded-xl border border-border/80 bg-card text-foreground text-[11px] leading-relaxed">
                {renderAIResponse(activeStreamingText)}
              </div>
            </motion.div>
          )}

          {/* Loading spinner */}
          {isLoading && !activeStreamingText && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex gap-3 mr-auto"
            >
              <div className="w-6 h-6 rounded-full shrink-0 flex items-center justify-center bg-primary text-primary-foreground shadow-sm select-none">
                <GraduationCap className="w-3.5 h-3.5" />
              </div>
              <div className="p-3 py-2 rounded-xl border border-border/80 bg-card text-muted-foreground flex items-center gap-2 select-none text-[10px] font-mono">
                <Loader2 className="w-3 h-3 animate-spin text-accent" />
                <span>Coach is thinking...</span>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        <div ref={chatEndRef} />
      </div>

      {/* Suggested small prompt shortcuts when active */}
      {messages.length > 0 && !isLoading && (
        <div className="px-4 py-2 border-t border-border/20 bg-secondary/10 flex gap-2 overflow-x-auto select-none shrink-0 scrollbar-none">
          {SUGGESTED_QUESTIONS.slice(0, 3).map((q) => (
            <button
              key={q}
              onClick={() => handleSend(q)}
              className="text-[9px] whitespace-nowrap bg-secondary/60 hover:bg-secondary border border-border/30 hover:border-border px-2 py-1 rounded text-muted-foreground hover:text-foreground transition-all cursor-pointer font-medium"
            >
              {q}
            </button>
          ))}
        </div>
      )}

      {/* Input controls form footer */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend(input);
        }}
        className="p-3 border-t border-border/40 bg-card/65 backdrop-blur shrink-0 flex gap-2"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={isLoading}
          placeholder="Ask about readability, nesting, refactoring..."
          className="flex-1 text-[11px] px-3.5 py-2.5 rounded-lg border border-border/80 bg-background/50 hover:border-border focus:border-accent focus:ring-1 focus:ring-accent/20 outline-none text-foreground transition-all placeholder:text-muted-foreground/60"
        />
        <Button
          type="submit"
          disabled={!input.trim() || isLoading}
          size="icon"
          className="h-9 w-9 rounded-lg shrink-0 flex items-center justify-center bg-primary text-primary-foreground hover:bg-primary/95 shadow-sm cursor-pointer"
        >
          {isLoading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
        </Button>
      </form>
    </div>
  );
}
