import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import {
  Ev3BatchResponse,
  Ev3LogAnalysis,
  Ev3MetricsResponse,
  Ev3SecurityStats,
  Ev3TestCase,
  Ev3TestResult
} from '../models/ev3.models';

@Injectable({
  providedIn: 'root'
})
export class ObservabilityEv3Service {
  private readonly baseUrl = `${environment.aiProxyUrl}/api/observability`;

  constructor(private http: HttpClient) {}

  getMetrics(): Observable<Ev3MetricsResponse> {
    return this.http.get<Ev3MetricsResponse>(`${this.baseUrl}/metrics`);
  }

  getLogAnalysis(): Observable<Ev3LogAnalysis> {
    return this.http.get<Ev3LogAnalysis>(`${this.baseUrl}/logs/analysis`);
  }

  getRawLogs(): Observable<{ content: string }> {
    return this.http.get<{ content: string }>(`${this.baseUrl}/logs/raw`);
  }

  clearLogs(): Observable<{ ok: boolean }> {
    return this.http.delete<{ ok: boolean }>(`${this.baseUrl}/logs`);
  }

  getSecurityStats(): Observable<Ev3SecurityStats> {
    return this.http.get<Ev3SecurityStats>(`${this.baseUrl}/security/stats`);
  }

  runTestCase(testCase: Ev3TestCase): Observable<Ev3TestResult> {
    return this.http.post<Ev3TestResult>(`${this.baseUrl}/test-run`, testCase);
  }

  runTestBatch(testCases: Ev3TestCase[]): Observable<Ev3BatchResponse> {
    return this.http.post<Ev3BatchResponse>(`${this.baseUrl}/test-batch`, {
      test_cases: testCases
    });
  }
}