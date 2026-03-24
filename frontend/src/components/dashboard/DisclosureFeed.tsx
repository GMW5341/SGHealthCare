import { useEffect, useState } from 'react';
import type { Disclosure } from '../../types';
import { getDisclosures } from '../../api/client';

const card: React.CSSProperties = {
  background: '#1c1f26',
  borderRadius: 8,
  padding: 20,
  border: '1px solid #30363d',
  maxHeight: 300,
  overflowY: 'auto',
};

const chipBase: React.CSSProperties = {
  display: 'inline-block',
  padding: '2px 8px',
  borderRadius: 10,
  fontSize: 11,
  marginRight: 4,
  fontWeight: 500,
};

const TAG_COLORS: Record<string, string> = {
  product: '#58a6ff',
  region: '#3fb950',
  event: '#d29922',
};

function TagChip({ text, kind }: { text: string; kind: string }) {
  const bg = TAG_COLORS[kind] ?? '#8b949e';
  return (
    <span style={{ ...chipBase, background: `${bg}22`, color: bg, border: `1px solid ${bg}44` }}>
      {text}
    </span>
  );
}

export default function DisclosureFeed() {
  const [items, setItems] = useState<Disclosure[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDisclosures({ limit: '10' })
      .then(setItems)
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>최근 공시</h3>
      {loading && <div style={{ color: '#8b949e', fontSize: 13 }}>로딩 중...</div>}
      {!loading && items.length === 0 && (
        <div style={{ color: '#8b949e', fontSize: 13 }}>공시 데이터가 없습니다.</div>
      )}
      {items.map((d) => (
        <div
          key={d.id}
          style={{ padding: '8px 0', borderBottom: '1px solid #21262d' }}
        >
          <div style={{ fontSize: 11, color: '#8b949e', marginBottom: 4 }}>
            {d.filed_at.slice(0, 10)}
          </div>
          <div style={{ fontSize: 13, color: '#e1e4e8', marginBottom: 4 }}>{d.title}</div>
          <div>
            {d.domain_tags.map((t, i) => (
              <span key={i}>
                {t.product_type !== 'UNKNOWN' && <TagChip text={t.product_type} kind="product" />}
                {t.region !== 'UNKNOWN' && <TagChip text={t.region} kind="region" />}
                {t.event_type !== 'UNKNOWN' && <TagChip text={t.event_type} kind="event" />}
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
