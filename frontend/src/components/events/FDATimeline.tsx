const milestones = [
  { date: '2025.05', label: '510(k) 신청', status: 'completed' as const, description: 'IAI FDA 510(k) 제출' },
  { date: '2025.08', label: '추가정보 요청 (추정)', status: 'estimated' as const, description: 'AI 요청 가능성 높음' },
  { date: '2026.03', label: '현재', status: 'current' as const, description: '심사 진행 중 (300일+ 경과)' },
  { date: '2026 Q2~Q3', label: '승인 예상', status: 'pending' as const, description: 'Base case 기준' },
];

const styles = {
  container: { position: 'relative' as const, padding: '20px 0' },
  line: { position: 'absolute' as const, top: 40, left: 40, right: 40, height: 3, background: '#2d333b' },
  nodes: { display: 'flex', justifyContent: 'space-between', position: 'relative' as const, zIndex: 1 },
  node: { display: 'flex', flexDirection: 'column' as const, alignItems: 'center', width: 140 },
  dot: (status: string) => ({
    width: 16,
    height: 16,
    borderRadius: '50%',
    background: status === 'completed' ? '#3fb950' : status === 'current' ? '#58a6ff' : status === 'estimated' ? '#d29922' : '#2d333b',
    border: status === 'current' ? '3px solid #58a6ff' : '2px solid #444c56',
    marginBottom: 8,
    boxShadow: status === 'current' ? '0 0 8px #58a6ff' : 'none',
  }) as React.CSSProperties,
  date: { fontSize: 13, fontWeight: 600, color: '#e1e4e8', marginBottom: 4 } as React.CSSProperties,
  label: { fontSize: 12, color: '#8b949e', textAlign: 'center' as const } as React.CSSProperties,
  desc: { fontSize: 11, color: '#6e7681', textAlign: 'center' as const, marginTop: 4 } as React.CSSProperties,
};

export default function FDATimeline() {
  return (
    <div style={styles.container}>
      <div style={styles.line} />
      <div style={styles.nodes}>
        {milestones.map((m) => (
          <div key={m.date} style={styles.node}>
            <div style={styles.dot(m.status)} />
            <div style={styles.date}>{m.date}</div>
            <div style={styles.label}>{m.label}</div>
            <div style={styles.desc}>{m.description}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
