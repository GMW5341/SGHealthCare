import type { Evidence } from '../../types';

interface Props {
  evidence: Evidence;
}

const TYPE_CONFIG: Record<Evidence['type'], { label: string; color: string }> = {
  positive: { label: '긍정적', color: '#3fb950' },
  negative: { label: '부정적', color: '#f85149' },
  context: { label: '맥락', color: '#58a6ff' },
};

const card: React.CSSProperties = {
  background: '#0f1117',
  borderRadius: 6,
  padding: 12,
  marginBottom: 10,
  border: '1px solid #21262d',
};

const badge: React.CSSProperties = {
  display: 'inline-block',
  padding: '2px 8px',
  borderRadius: 10,
  fontSize: 11,
  fontWeight: 600,
  marginBottom: 6,
};

const source: React.CSSProperties = {
  fontSize: 11,
  color: '#8b949e',
  marginBottom: 4,
};

const content: React.CSSProperties = {
  fontSize: 13,
  color: '#e1e4e8',
  lineHeight: 1.5,
};

export default function EvidenceCard({ evidence }: Props) {
  const cfg = TYPE_CONFIG[evidence.type];

  return (
    <div style={card}>
      <span
        style={{
          ...badge,
          background: `${cfg.color}22`,
          color: cfg.color,
          border: `1px solid ${cfg.color}44`,
        }}
      >
        {cfg.label}
      </span>
      <div style={source}>{evidence.source}</div>
      <div style={content}>{evidence.content}</div>
    </div>
  );
}
