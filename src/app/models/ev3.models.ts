export interface Ev3MetricsSummary {
  total_requests: number;
  total_errors: number;
  total_blocked: number;
  avg_latency_ms: number;
  min_latency_ms: number;
  max_latency_ms: number;
}

export interface Ev3CallRecord {
  trace_id: string;
  intent: string;
  duration_ms: number;
  success: boolean;
  blocked: boolean;
  timestamp: number;
}

export interface Ev3MetricsResponse {
  summary: Ev3MetricsSummary;
  call_history: Ev3CallRecord[];
}

export interface Ev3LogAnalysis {
  total_entries: number;
  total_inputs: number;
  total_outputs: number;
  total_errors: number;
  total_blocked: number;
  unique_traces: number;
  incomplete_traces: number;
  incomplete_trace_ids: string[];
}

export interface Ev3TestResult {
  trace_id: string;
  answer: string;
  success: boolean;
  blocked: boolean;
  block_reason: string;
  duration_ms: number;
  precision: number;
  matched_keywords: string[];
  missing_keywords: string[];
}

export interface Ev3BatchResult {
  label: string;
  trace_id: string;
  answer: string;
  success: boolean;
  blocked: boolean;
  block_reason: string;
  duration_ms: number;
  precision: number;
  matched_keywords: string[];
  missing_keywords: string[];
}

export interface Ev3BatchResponse {
  results: Ev3BatchResult[];
  summary: {
    total: number;
    avg_precision: number;
    avg_latency_ms: number;
    errors: number;
    blocked: number;
  };
}

export interface Ev3TestCase {
  label: string;
  session_id: string;
  user_message: string;
  expected_keywords: string[];
  metadata: Record<string, unknown>;
}

export interface Ev3SecurityStats {
  total_patterns: number;
  patterns: string[];
  ethical_disclaimer: string;
}