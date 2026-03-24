interface Props {
  bear: number;
  base: number;
  bull: number;
  currentPrice: number;
}

const styles: Record<string, React.CSSProperties> = {
  card: {
    background: '#1c1f26',
    borderRadius: 8,
    padding: 20,
    border: '1px solid #30363d',
  },
  barContainer: {
    position: 'relative' as const,
    height: 40,
    borderRadius: 6,
    overflow: 'visible',
    marginTop: 30,
    marginBottom: 40,
    display: 'flex',
  },
  labels: {
    display: 'flex',
    justifyContent: 'space-between',
    fontSize: 12,
    marginTop: 8,
  },
};

export default function TargetPriceBar({ bear, base, bull, currentPrice }: Props) {
  const min = Math.min(bear, currentPrice) * 0.9;
  const max = bull * 1.1;
  const range = max - min;

  const toPercent = (val: number) => ((val - min) / range) * 100;

  const bearPct = toPercent(bear);
  const basePct = toPercent(base);
  const bullPct = toPercent(bull);
  const currentPct = toPercent(currentPrice);

  return (
    <div style={styles.card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>목표주가 범위</h3>

      <div style={{ position: 'relative', height: 100, marginTop: 20 }}>
        {/* Background bar */}
        <div
          style={{
            position: 'absolute',
            top: 30,
            left: `${bearPct}%`,
            width: `${bullPct - bearPct}%`,
            height: 16,
            borderRadius: 8,
            background: 'linear-gradient(to right, #f8514944, #58a6ff44, #3fb95044)',
          }}
        />

        {/* Bear marker */}
        <div style={{ position: 'absolute', left: `${bearPct}%`, top: 0, transform: 'translateX(-50%)', textAlign: 'center' }}>
          <div style={{ fontSize: 11, color: '#f85149', marginBottom: 4 }}>Bear</div>
          <div style={{ fontSize: 13, color: '#f85149', fontWeight: 700 }}>{bear.toLocaleString()}원</div>
          <div style={{ width: 2, height: 20, background: '#f85149', margin: '4px auto 0' }} />
        </div>

        {/* Base marker */}
        <div style={{ position: 'absolute', left: `${basePct}%`, top: 0, transform: 'translateX(-50%)', textAlign: 'center' }}>
          <div style={{ fontSize: 11, color: '#58a6ff', marginBottom: 4 }}>Base</div>
          <div style={{ fontSize: 13, color: '#58a6ff', fontWeight: 700 }}>{base.toLocaleString()}원</div>
          <div style={{ width: 2, height: 20, background: '#58a6ff', margin: '4px auto 0' }} />
        </div>

        {/* Bull marker */}
        <div style={{ position: 'absolute', left: `${bullPct}%`, top: 0, transform: 'translateX(-50%)', textAlign: 'center' }}>
          <div style={{ fontSize: 11, color: '#3fb950', marginBottom: 4 }}>Bull</div>
          <div style={{ fontSize: 13, color: '#3fb950', fontWeight: 700 }}>{bull.toLocaleString()}원</div>
          <div style={{ width: 2, height: 20, background: '#3fb950', margin: '4px auto 0' }} />
        </div>

        {/* Current price marker */}
        <div
          style={{
            position: 'absolute',
            left: `${currentPct}%`,
            top: 24,
            transform: 'translateX(-50%)',
            textAlign: 'center',
          }}
        >
          <div
            style={{
              width: 2,
              height: 28,
              background: '#e1e4e8',
              margin: '0 auto',
              borderLeft: '1px dashed #e1e4e8',
              borderRight: '1px dashed #e1e4e8',
            }}
          />
          <div style={{ fontSize: 11, color: '#e1e4e8', marginTop: 4 }}>현재가</div>
          <div style={{ fontSize: 13, color: '#e1e4e8', fontWeight: 700 }}>
            {currentPrice.toLocaleString()}원
          </div>
        </div>
      </div>
    </div>
  );
}
