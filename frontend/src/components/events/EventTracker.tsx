import { useState, useEffect } from 'react';
import { getEvents } from '../../api/client';
import type { TrackedEvent } from '../../types';
import FDATimeline from './FDATimeline';

const styles = {
  page: { padding: 24 } as React.CSSProperties,
  title: { fontSize: 24, fontWeight: 700, marginBottom: 20, color: '#e1e4e8' } as React.CSSProperties,
  card: { background: '#1c1f26', borderRadius: 8, padding: 20, marginBottom: 20 } as React.CSSProperties,
  sectionTitle: { fontSize: 18, fontWeight: 600, color: '#e1e4e8', marginBottom: 12 } as React.CSSProperties,
  table: { width: '100%', borderCollapse: 'collapse' as const },
  th: { textAlign: 'left' as const, padding: '8px 12px', color: '#8b949e', fontSize: 13, borderBottom: '1px solid #2d333b' },
  td: { padding: '10px 12px', color: '#e1e4e8', fontSize: 14, borderBottom: '1px solid #1c1f26' },
  statusBadge: (status: string) => ({
    display: 'inline-block',
    padding: '2px 8px',
    borderRadius: 12,
    fontSize: 12,
    fontWeight: 600,
    background: status === 'completed' ? '#238636' : status === 'in_progress' ? '#1f6feb' : status === 'failed' ? '#da3633' : '#2d333b',
    color: '#fff',
  }) as React.CSSProperties,
  probBar: { background: '#2d333b', borderRadius: 4, height: 8, width: 100, overflow: 'hidden' as const },
  probFill: (pct: number) => ({
    background: pct > 0.6 ? '#3fb950' : pct > 0.3 ? '#d29922' : '#f85149',
    height: '100%',
    width: `${pct * 100}%`,
    borderRadius: 4,
  }) as React.CSSProperties,
};

const STATUS_LABELS: Record<string, string> = {
  pending: '대기',
  in_progress: '진행중',
  completed: '완료',
  failed: '미달성',
};

const DEFAULT_EVENTS: TrackedEvent[] = [
  { id: '1', name: 'FDA 510(k) 승인', type: 'FDA', status: 'in_progress', probability: 0.70, expected_date: '2026-Q3', description: 'IAI MRI 노이즈 캔슬링 FDA 심사', ev_impact_pct: 15 },
  { id: '2', name: '서울메디컬센터 1호점 개원', type: 'CENTER', status: 'completed', probability: 1.0, expected_date: '2025-09', description: '카자흐스탄 알마티', ev_impact_pct: 5 },
  { id: '3', name: '서울메디컬센터 2호점 계약', type: 'CENTER', status: 'pending', probability: 0.60, expected_date: '2026-H1', description: '2호점 위치 미정', ev_impact_pct: 8 },
  { id: '4', name: '대형 수주 (50억+)', type: 'CONTRACT', status: 'pending', probability: 0.50, expected_date: '2026', description: 'CT/MRI 대형 패키지 딜', ev_impact_pct: 5 },
  { id: '5', name: '이천 공장 증축', type: 'CONTRACT', status: 'in_progress', probability: 0.90, expected_date: '2027', description: '현재 대비 3배 확대', ev_impact_pct: 10 },
];

export default function EventTracker() {
  const [events, setEvents] = useState<TrackedEvent[]>(DEFAULT_EVENTS);

  useEffect(() => {
    getEvents().then(setEvents).catch(() => {});
  }, []);

  return (
    <div style={styles.page}>
      <h1 style={styles.title}>이벤트 트래커</h1>

      <div style={styles.card}>
        <div style={styles.sectionTitle}>FDA 510(k) 타임라인</div>
        <FDATimeline />
      </div>

      <div style={styles.card}>
        <div style={styles.sectionTitle}>주요 이벤트 현황</div>
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={styles.th}>이벤트</th>
              <th style={styles.th}>유형</th>
              <th style={styles.th}>상태</th>
              <th style={styles.th}>확률</th>
              <th style={styles.th}>예상 시점</th>
              <th style={styles.th}>EV 영향</th>
              <th style={styles.th}>설명</th>
            </tr>
          </thead>
          <tbody>
            {events.map((evt) => (
              <tr key={evt.id}>
                <td style={styles.td}>{evt.name}</td>
                <td style={styles.td}>{evt.type}</td>
                <td style={styles.td}>
                  <span style={styles.statusBadge(evt.status)}>
                    {STATUS_LABELS[evt.status] ?? evt.status}
                  </span>
                </td>
                <td style={styles.td}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <div style={styles.probBar}>
                      <div style={styles.probFill(evt.probability)} />
                    </div>
                    <span>{(evt.probability * 100).toFixed(0)}%</span>
                  </div>
                </td>
                <td style={styles.td}>{evt.expected_date}</td>
                <td style={styles.td}>+{evt.ev_impact_pct}%</td>
                <td style={{ ...styles.td, color: '#8b949e' }}>{evt.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
