const card: React.CSSProperties = {
  background: '#1c1f26',
  borderRadius: 8,
  padding: 20,
  border: '1px solid #30363d',
};

const row: React.CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  padding: '8px 0',
  borderBottom: '1px solid #21262d',
};

const label: React.CSSProperties = { color: '#8b949e', fontSize: 13 };
const value: React.CSSProperties = { color: '#e1e4e8', fontSize: 14, fontWeight: 600 };

export default function MarketCapCard() {
  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>시장 정보</h3>
      <div style={row}>
        <span style={label}>현재가</span>
        <span style={{ ...value, color: '#3fb950' }}>12,500원</span>
      </div>
      <div style={row}>
        <span style={label}>시가총액</span>
        <span style={value}>2,563억원</span>
      </div>
      <div style={row}>
        <span style={label}>발행주식수</span>
        <span style={value}>20,500,000주</span>
      </div>
      <div style={row}>
        <span style={label}>52주 최고</span>
        <span style={{ ...value, color: '#3fb950' }}>15,200원</span>
      </div>
      <div style={{ ...row, borderBottom: 'none' }}>
        <span style={label}>52주 최저</span>
        <span style={{ ...value, color: '#f85149' }}>8,800원</span>
      </div>
    </div>
  );
}
