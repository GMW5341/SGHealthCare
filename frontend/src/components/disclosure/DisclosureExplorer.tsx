import { useEffect, useState, useCallback } from 'react';
import type { Disclosure, ProductType, RegionType, EventType } from '../../types';
import { getDisclosures } from '../../api/client';
import DomainTagFilter from './DomainTagFilter';

const PRODUCT_OPTIONS: { value: string; label: string }[] = [
  { value: '', label: '전체 제품' },
  { value: 'MRI', label: 'MRI' },
  { value: 'CT', label: 'CT' },
  { value: 'XRAY', label: 'X-ray' },
  { value: 'AI_SW', label: 'AI SW' },
  { value: 'ULTRASOUND', label: '초음파' },
  { value: 'DENTAL', label: '치과' },
];

const REGION_OPTIONS: { value: string; label: string }[] = [
  { value: '', label: '전체 지역' },
  { value: 'CENTRAL_ASIA', label: '중앙아시아' },
  { value: 'SOUTH_AMERICA', label: '남미' },
  { value: 'SOUTHEAST_ASIA', label: '동남아' },
  { value: 'MIDDLE_EAST', label: '중동' },
  { value: 'NORTH_AMERICA', label: '북미' },
  { value: 'DOMESTIC', label: '국내' },
];

const EVENT_OPTIONS: { value: string; label: string }[] = [
  { value: '', label: '전체 이벤트' },
  { value: 'FDA', label: 'FDA' },
  { value: 'CENTER', label: '센터' },
  { value: 'DILUTION', label: '희석' },
  { value: 'PARTNERSHIP', label: '파트너십' },
  { value: 'CONTRACT', label: '계약' },
];

const styles: Record<string, React.CSSProperties> = {
  filters: { display: 'flex', gap: 12, marginBottom: 20, flexWrap: 'wrap' },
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
  chip: {
    display: 'inline-block',
    padding: '2px 6px',
    borderRadius: 8,
    fontSize: 11,
    marginRight: 4,
  },
};

function formatAmount(n: number | null): string {
  if (n == null) return '-';
  if (n >= 1e8) return `${(n / 1e8).toFixed(1)}억`;
  if (n >= 1e4) return `${(n / 1e4).toFixed(0)}만`;
  return n.toLocaleString();
}

export default function DisclosureExplorer() {
  const [items, setItems] = useState<Disclosure[]>([]);
  const [loading, setLoading] = useState(true);
  const [product, setProduct] = useState('');
  const [region, setRegion] = useState('');
  const [event, setEvent] = useState('');

  const fetchData = useCallback(() => {
    setLoading(true);
    const params: Record<string, string> = {};
    if (product) params.product_type = product;
    if (region) params.region = region;
    if (event) params.event_type = event;
    getDisclosures(params)
      .then(setItems)
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, [product, region, event]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return (
    <div>
      <h2 style={{ margin: '0 0 20px', fontSize: 20, fontWeight: 600 }}>공시 탐색기</h2>
      <div style={styles.filters}>
        <DomainTagFilter label="제품" options={PRODUCT_OPTIONS} value={product} onChange={setProduct} />
        <DomainTagFilter label="지역" options={REGION_OPTIONS} value={region} onChange={setRegion} />
        <DomainTagFilter label="이벤트" options={EVENT_OPTIONS} value={event} onChange={setEvent} />
      </div>
      {loading ? (
        <div style={{ color: '#8b949e', textAlign: 'center', padding: 40 }}>로딩 중...</div>
      ) : (
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={styles.th}>공시일</th>
              <th style={styles.th}>제목</th>
              <th style={styles.th}>제품</th>
              <th style={styles.th}>지역</th>
              <th style={styles.th}>이벤트</th>
              <th style={styles.th}>금액</th>
            </tr>
          </thead>
          <tbody>
            {items.length === 0 && (
              <tr>
                <td style={{ ...styles.td, textAlign: 'center', color: '#8b949e' }} colSpan={6}>
                  검색 결과가 없습니다.
                </td>
              </tr>
            )}
            {items.map((d) => {
              const tag = d.domain_tags[0];
              return (
                <tr key={d.id}>
                  <td style={styles.td}>{d.filed_at.slice(0, 10)}</td>
                  <td style={{ ...styles.td, maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{d.title}</td>
                  <td style={styles.td}>
                    {tag && tag.product_type !== 'UNKNOWN' && (
                      <span style={{ ...styles.chip, background: '#58a6ff22', color: '#58a6ff' }}>
                        {tag.product_type}
                      </span>
                    )}
                  </td>
                  <td style={styles.td}>
                    {tag && tag.region !== 'UNKNOWN' && (
                      <span style={{ ...styles.chip, background: '#3fb95022', color: '#3fb950' }}>
                        {tag.region}
                      </span>
                    )}
                  </td>
                  <td style={styles.td}>
                    {tag && tag.event_type !== 'UNKNOWN' && (
                      <span style={{ ...styles.chip, background: '#d2992222', color: '#d29922' }}>
                        {tag.event_type}
                      </span>
                    )}
                  </td>
                  <td style={styles.td}>{tag ? formatAmount(tag.amount) : '-'}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
