import type { BenchmarkItem } from '../../types';

const styles: Record<string, React.CSSProperties> = {
  card: {
    background: '#1c1f26',
    borderRadius: 8,
    padding: 20,
    border: '1px solid #30363d',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse' as const,
    fontSize: 13,
  },
  th: {
    textAlign: 'left' as const,
    padding: '10px 12px',
    borderBottom: '2px solid #30363d',
    color: '#8b949e',
    fontSize: 12,
    fontWeight: 600,
  },
  td: {
    padding: '10px 12px',
    borderBottom: '1px solid #21262d',
    color: '#e1e4e8',
  },
  category: {
    padding: '10px 12px',
    borderBottom: '1px solid #21262d',
    color: '#8b949e',
    fontWeight: 500,
  },
};

const STATIC_DATA: BenchmarkItem[] = [
  { category: 'SW 아키텍처', airs_medical: '클라우드 기반 SaaS', sg_healthcare: 'On-premise + 번들' },
  { category: 'FDA 상태', airs_medical: '510(k) 승인 완료', sg_healthcare: '510(k) 신청 예정 (2025)' },
  { category: '설치 기관', airs_medical: '글로벌 200+', sg_healthcare: '국내 30개 (추정)' },
  { category: '벤더 호환', airs_medical: '멀티벤더 (GE, Siemens, Philips)', sg_healthcare: '자사 MRI 중심 (번들 70%)' },
  { category: '매출 구조', airs_medical: 'SaaS 반복 매출', sg_healthcare: 'HW 번들 + 라이선스' },
  { category: '밸류에이션', airs_medical: 'PSR 20-30x', sg_healthcare: '아직 미미한 SW 매출' },
  { category: '수익성', airs_medical: '적자 (R&D 투자 단계)', sg_healthcare: 'HW 본업 흑자' },
];

export default function AirsBenchmark() {
  return (
    <div style={styles.card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>
        Airs Medical vs SG Healthcare 비교
      </h3>
      <table style={styles.table}>
        <thead>
          <tr>
            <th style={styles.th}>항목</th>
            <th style={styles.th}>Airs Medical</th>
            <th style={styles.th}>SG Healthcare</th>
          </tr>
        </thead>
        <tbody>
          {STATIC_DATA.map((row, i) => (
            <tr key={i}>
              <td style={styles.category}>{row.category}</td>
              <td style={styles.td}>{row.airs_medical}</td>
              <td style={styles.td}>{row.sg_healthcare}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
