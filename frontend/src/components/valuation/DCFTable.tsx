import type { DCFResult } from '../../types';

interface Props {
  dcf: DCFResult | null;
}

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
    padding: '8px 12px',
    borderBottom: '2px solid #30363d',
    color: '#8b949e',
    fontSize: 12,
    fontWeight: 600,
  },
  td: {
    padding: '8px 12px',
    borderBottom: '1px solid #21262d',
    color: '#e1e4e8',
  },
  highlight: {
    padding: '8px 12px',
    borderBottom: '1px solid #21262d',
    color: '#58a6ff',
    fontWeight: 700,
  },
};

function formatBillion(n: number): string {
  return `${(n / 100).toFixed(1)}억원`;
}

export default function DCFTable({ dcf }: Props) {
  if (!dcf) {
    return (
      <div style={styles.card}>
        <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>DCF 밸류에이션</h3>
        <div style={{ color: '#8b949e', fontSize: 13, textAlign: 'center', padding: 20 }}>
          밸류에이션을 실행하면 DCF 결과가 표시됩니다.
        </div>
      </div>
    );
  }

  return (
    <div style={styles.card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>DCF 밸류에이션</h3>
      <table style={styles.table}>
        <thead>
          <tr>
            <th style={styles.th}>항목</th>
            <th style={{ ...styles.th, textAlign: 'right' }}>금액</th>
          </tr>
        </thead>
        <tbody>
          {dcf.fcff_projections.map((fcff, i) => (
            <tr key={i}>
              <td style={styles.td}>FCFF Year {i + 1}</td>
              <td style={{ ...styles.td, textAlign: 'right' }}>{formatBillion(fcff)}</td>
            </tr>
          ))}
          <tr>
            <td style={styles.td}>Terminal Value</td>
            <td style={{ ...styles.td, textAlign: 'right' }}>{formatBillion(dcf.terminal_value)}</td>
          </tr>
          <tr>
            <td style={styles.td}>Enterprise Value (PV)</td>
            <td style={{ ...styles.td, textAlign: 'right' }}>{formatBillion(dcf.enterprise_value)}</td>
          </tr>
          <tr>
            <td style={styles.td}>Equity Value</td>
            <td style={{ ...styles.td, textAlign: 'right' }}>{formatBillion(dcf.equity_value)}</td>
          </tr>
          <tr>
            <td style={{ ...styles.td, fontWeight: 700, color: '#e1e4e8' }}>목표주가</td>
            <td style={{ ...styles.highlight, textAlign: 'right' }}>
              {dcf.target_price.toLocaleString()}원
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}
