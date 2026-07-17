'use client';

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { CodeLensApi } from '@/lib/api';

interface RenameModalProps {
  isOpen: boolean;
  onClose: () => void;
  submissionId: string;
  currentName: string;
  onRenameSuccess: (newName: string) => void;
}

export function RenameModal({
  isOpen,
  onClose,
  submissionId,
  currentName,
  onRenameSuccess,
}: RenameModalProps) {
  const [name, setName] = useState(currentName);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  // Sync state when opening modal
  useEffect(() => {
    if (isOpen) {
      setName(currentName);
      setError(null);
    }
  }, [isOpen, currentName]);

  const handleSave = async () => {
    const trimmedName = name.trim();
    if (!trimmedName) {
      setError('Display name cannot be empty.');
      return;
    }
    if (trimmedName.length > 80) {
      setError('Display name cannot exceed 80 characters.');
      return;
    }

    try {
      setSaving(true);
      setError(null);
      await CodeLensApi.renameSubmission(submissionId, trimmedName);
      onRenameSuccess(trimmedName);
      onClose();
    } catch (e: any) {
      setError(e.message || 'Failed to rename submission.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          {/* Backdrop overlay */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-background/80 backdrop-blur-sm"
          />

          {/* Modal Container */}
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 10 }}
            transition={{ type: 'spring', duration: 0.3 }}
            className="relative w-full max-w-md bg-card border border-border/80 shadow-2xl rounded-xl p-6 text-left select-none z-10 font-sans"
          >
            {/* Close Button */}
            <button
              onClick={onClose}
              className="absolute right-4 top-4 text-muted-foreground hover:text-foreground p-1 rounded-md hover:bg-secondary transition-colors cursor-pointer"
            >
              <X className="w-4.5 h-4.5" />
            </button>

            {/* Header */}
            <div className="mb-5">
              <h3 className="text-base font-bold text-foreground">Rename Submission</h3>
              <p className="text-xs text-muted-foreground mt-1">
                Enter a descriptive display name. The original filename is preserved internally.
              </p>
            </div>

            {/* Form Input */}
            <div className="space-y-4">
              <div>
                <label htmlFor="displayName" className="text-xs font-semibold text-muted-foreground block mb-1.5">
                  Display Name
                </label>
                <input
                  id="displayName"
                  type="text"
                  value={name}
                  onChange={(e) => {
                    setName(e.target.value);
                    if (error) setError(null);
                  }}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleSave();
                  }}
                  autoFocus
                  placeholder="e.g. Binary Search Tree"
                  maxLength={100}
                  className="w-full h-9 px-3 rounded-lg border border-border bg-background text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-accent"
                />
                
                {/* Character Count */}
                <div className="flex justify-between items-center mt-1 text-[10px]">
                  <span className="text-destructive font-semibold">{error}</span>
                  <span className={`font-semibold ml-auto ${name.length > 80 ? 'text-destructive' : 'text-muted-foreground/60'}`}>
                    {name.length}/80
                  </span>
                </div>
              </div>

              {/* Actions Footer */}
              <div className="flex items-center justify-end gap-2.5 pt-2 border-t border-border/50">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={onClose}
                  disabled={saving}
                  className="h-8.5 px-4 cursor-pointer"
                >
                  Cancel
                </Button>
                <Button
                  size="sm"
                  onClick={handleSave}
                  disabled={saving}
                  className="h-8.5 px-4 bg-primary text-primary-foreground hover:bg-primary/90 flex items-center gap-1.5 cursor-pointer"
                >
                  {saving ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Saving...</span>
                    </>
                  ) : (
                    <span>Save</span>
                  )}
                </Button>
              </div>
            </div>

          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
