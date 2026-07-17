export interface ErrorDetail {
  code: string;
  message: string;
}

export interface Envelope<T> {
  success: boolean;
  data: T | null;
  error: ErrorDetail | null;
}

export interface HealthData {
  status: 'ok' | 'degraded';
  db: 'ok' | 'unreachable';
  version: string;
  registered_analyzers: string[];
}

export interface SubmissionCreatedData {
  submission_id: string;
  status: 'pending' | 'completed' | 'failed';
}

export interface SubmissionData {
  submission_id: string;
  language: string;
  status: 'pending' | 'completed' | 'failed';
  submitted_at: string; // ISO8601
  filename?: string;
  display_name?: string;
}

export interface Finding {
  type: string;
  severity: 'info' | 'warning' | 'error';
  message: string;
  line: number | null;
  symbol: string | null;
}

export interface MetricResult {
  metric_name: string;
  score: number;
  raw_values: Record<string, any>;
  findings: Finding[];
}

export interface DimensionScore {
  name: string;
  score: number;
  label: 'Excellent' | 'Good' | 'Needs Improvement' | 'Poor' | 'Critical';
  summary: string;
  contributing_metrics: Record<string, number>;
  metric_weights: Record<string, number>;
  top_issues: string[];
}

export interface QualityReport {
  dimensions: Record<string, DimensionScore>;
}

export interface AnalysisResultData {
  submission_id: string;
  overall_score: number | null;
  parse_success: boolean;
  parse_error: string | null;
  analyzer_version: string;
  analyzed_at: string; // ISO8601
  metrics: MetricResult[];
  quality_report: QualityReport | null;
  filename?: string;
  display_name?: string;
}

// Local Submission History storage helper
export interface LocalHistoryItem {
  id: string;
  language: string;
  submittedAt: string;
  score?: number;
  status: 'pending' | 'completed' | 'failed';
  codeSnippet: string;
  fullCode?: string;
  filename?: string;
  displayName?: string;
}

const LOCAL_STORAGE_KEY = 'codelens_submissions_history';

export function getLocalHistory(): LocalHistoryItem[] {
  if (typeof window === 'undefined') return [];
  try {
    const raw = localStorage.getItem(LOCAL_STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch (e) {
    console.error('Failed to parse local history', e);
    return [];
  }
}

export function saveLocalHistory(items: LocalHistoryItem[]) {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(items));
  } catch (e) {
    console.error('Failed to save local history', e);
  }
}

export function addToLocalHistory(item: LocalHistoryItem) {
  const current = getLocalHistory();
  // Avoid duplicates
  const filtered = current.filter(i => i.id !== item.id);
  const updated = [item, ...filtered];
  saveLocalHistory(updated.slice(0, 50)); // Limit to last 50 submissions
}

export function updateLocalHistoryItem(id: string, updates: Partial<LocalHistoryItem>) {
  const current = getLocalHistory();
  const updated = current.map(item => {
    if (item.id === id) {
      return { ...item, ...updates };
    }
    return item;
  });
  saveLocalHistory(updated);
}

// API fetching wrapper
async function apiFetch<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    // Attempt to extract structured error from envelope
    try {
      const envelope: Envelope<any> = await response.json();
      if (envelope.error) {
        throw new Error(envelope.error.message || `API Error: ${response.status}`);
      }
    } catch (e: any) {
      if (e.message && !e.message.includes('JSON')) {
        throw e;
      }
    }
    throw new Error(`HTTP Error ${response.status}: ${response.statusText}`);
  }

  const envelope: Envelope<T> = await response.json();
  if (!envelope.success || envelope.data === null) {
    throw new Error(envelope.error?.message || 'Request failed without specific error message');
  }

  return envelope.data;
}

export const CodeLensApi = {
  async getHealth(): Promise<HealthData> {
    return apiFetch<HealthData>('/v1/health');
  },

  async createSubmission(sourceCode: string, language: string = 'python'): Promise<SubmissionCreatedData> {
    const data = await apiFetch<SubmissionCreatedData>('/v1/submissions', {
      method: 'POST',
      body: JSON.stringify({
        language,
        source_code: sourceCode,
      }),
    });

    const inferredFilename = language === 'python' ? 'workspace.py' : language === 'java' ? 'workspace.java' : 'workspace.cpp';

    // Add to local history instantly
    addToLocalHistory({
      id: data.submission_id,
      language,
      submittedAt: new Date().toISOString(),
      status: 'pending',
      codeSnippet: sourceCode.slice(0, 150),
      fullCode: sourceCode,
      filename: inferredFilename,
    });

    return data;
  },

  async getSubmission(id: string): Promise<SubmissionData> {
    const data = await apiFetch<SubmissionData>(`/v1/submissions/${id}`);
    updateLocalHistoryItem(id, {
      status: data.status as any,
      displayName: data.display_name,
      filename: data.filename
    });
    return data;
  },

  async getResults(id: string): Promise<AnalysisResultData> {
    const data = await apiFetch<AnalysisResultData>(`/v1/submissions/${id}/results`);
    // Once results are loaded, cache the overall score in history
    if (data.overall_score !== null) {
      updateLocalHistoryItem(id, {
        score: data.overall_score,
        status: data.parse_success ? 'completed' : 'failed',
        displayName: data.display_name,
        filename: data.filename
      });
    } else if (!data.parse_success) {
      updateLocalHistoryItem(id, {
        status: 'failed',
        displayName: data.display_name,
        filename: data.filename
      });
    }
    return data;
  },

  async renameSubmission(id: string, displayName: string): Promise<SubmissionData> {
    const data = await apiFetch<SubmissionData>(`/v1/submissions/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ display_name: displayName }),
    });
    updateLocalHistoryItem(id, { displayName: data.display_name });
    return data;
  }
};
