'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, useEffect, useCallback } from 'react';
import { CodeLensApi, LocalHistoryItem, getLocalHistory } from '@/lib/api';

// Hook for health indicator
export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => CodeLensApi.getHealth(),
    refetchInterval: 15000, // Poll health every 15s
    retry: 2,
  });
}

// Hook to get local history
export function useRecentSubmissions() {
  const [history, setHistory] = useState<LocalHistoryItem[]>([]);

  const refreshHistory = useCallback(() => {
    setHistory(getLocalHistory());
  }, []);

  useEffect(() => {
    refreshHistory();
    // Set up a custom event or poll to sync if needed, but standard read on mount is fine
  }, [refreshHistory]);

  return {
    history,
    refreshHistory,
  };
}

// Hook for full submission lifecycle polling and results
export function useSubmission(submissionId: string | undefined) {
  const queryClient = useQueryClient();

  // 1. Fetch submission metadata to determine status
  const submissionQuery = useQuery({
    queryKey: ['submission', submissionId],
    queryFn: () => CodeLensApi.getSubmission(submissionId!),
    enabled: !!submissionId,
    // Poll every 1s if status is pending
    refetchInterval: (query) => {
      const data = query.state.data;
      if (!data) return false;
      return data.status === 'pending' ? 1000 : false;
    },
  });

  const status = submissionQuery.data?.status;

  // 2. Fetch results once status is completed or failed
  const resultsQuery = useQuery({
    queryKey: ['results', submissionId],
    queryFn: () => CodeLensApi.getResults(submissionId!),
    enabled: !!submissionId && status !== undefined && status !== 'pending',
    retry: (failureCount, error: any) => {
      // Don't retry on 409 or 404
      if (error.message?.includes('409') || error.message?.includes('404')) {
        return false;
      }
      return failureCount < 3;
    },
  });

  return {
    submission: submissionQuery.data,
    results: resultsQuery.data,
    isLoading: submissionQuery.isLoading || (status !== 'pending' && resultsQuery.isLoading),
    isError: submissionQuery.isError || resultsQuery.isError,
    error: submissionQuery.error || resultsQuery.error,
    status,
    refetch: () => {
      submissionQuery.refetch();
      resultsQuery.refetch();
    }
  };
}

// Hook to create submission
export function useCreateSubmission() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ sourceCode, language }: { sourceCode: string; language: string }) =>
      CodeLensApi.createSubmission(sourceCode, language),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['submission', data.submission_id] });
    },
  });
}
