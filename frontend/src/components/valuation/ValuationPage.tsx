import { useState } from 'react';
import { useValuationStore } from '../../stores/valuationStore';
import { useSimulationStore } from '../../stores/simulationStore';
import { valuate } from '../../api/client';
import SOTPWaterfall from './SOTPWaterfall';
import DCFTable from './DCFTable';
import AirsBenchmark from './AirsBenchmark';
import TargetPriceBar from './TargetPriceBar';
import GuardrailSlider from '../simulation/GuardrailSlider';

const styles: Record<string, React.CSSProperties> = {
  grid: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: 20,
    marginBottom: 20,
  },
  multiplesCard: {
    background: '#1c1f26',
    borderRadius: 8,
    padding: 20,
    border: '1px solid #30363d',
    marginBottom: 20,
  },
  runBtn: {
    padding: '12px 32px',
    fontSize: 14,
    fontWeight: 700,
    color: '#ffffff',
    background: '#58a6ff',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    marginBottom: 20,
  },
  runBtnDisabled: {
    opacity: 0.5,
    cursor: 'not-allowed',
  },
  error: {
    color: '#f85149',
    fontSize: 13,
    marginBottom: 12,
  },
  warning: {
    color: '#d29922',
    fontSize: 13,
    background: '#d2992218',
    padding: '10px 16px',
    borderRadius: 6,
    marginBottom: 20,
  },
};

export default function ValuationPage() {
  const valStore = useValuationStore();
  const simResult = useSimulationStore((s) => s.result);
  const scenario = useSimulationStore((s) => s.scenario);
  const [error, setError] = useState('');

  const currentResult = valStore.results[scenario] ?? null;

  const handleRun = async () => {
    if (!simResult) return;
    valStore.setLoading(true);
    setError('');
    try {
      const result = await valuate({
        simulation: simResult,
        multiples: valStore.multiples,
        dcf_params: valStore.dcfParams,
        events: valStore.events,
      });
      valStore.setResult(scenario, result);
    } catch (e: any) {
      setError(e.message || '밸류에이션 산출 중 오류가 발생했습니다.');
    } finally {
      valStore.setLoading(false);
    }
  };

  const bearResult = valStore.results['bear'];
  const baseResult = valStore.results['base'];
  const bullResult = valStore.results['bull'];

  return (
    <div>
      <h2 style={{ margin: '0 0 20px', fontSize: 20, fontWeight: 600 }}>밸류에이션</h2>

      {!simResult && (
        <div style={styles.warning}>
          시뮬레이션을 먼저 실행해주세요. 시뮬레이션 결과를 기반으로 밸류에이션이 산출됩니다.
        </div>
      )}

      <div style={styles.multiplesCard}>
        <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>멀티플 설정</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 20 }}>
          <GuardrailSlider
            label="HW EV/EBITDA"
            variable="hw_ev_ebitda"
            min={8}
            max={15}
            step={0.5}
            value={valStore.multiples.hw_ev_ebitda}
            unit="x"
            onChange={(v) => valStore.setMultiples({ hw_ev_ebitda: v })}
            guardrailText="의료기기 업종 평균 EV/EBITDA 10-14x"
          />
          <GuardrailSlider
            label="SW P/S"
            variable="sw_ps"
            min={10}
            max={30}
            step={1}
            value={valStore.multiples.sw_ps}
            unit="x"
            onChange={(v) => valStore.setMultiples({ sw_ps: v })}
            guardrailText="AI 의료 SW 비교기업 PSR 15-25x"
          />
          <GuardrailSlider
            label="Center EV/EBITDA"
            variable="center_ev_ebitda"
            min={10}
            max={20}
            step={0.5}
            value={valStore.multiples.center_ev_ebitda}
            unit="x"
            onChange={(v) => valStore.setMultiples({ center_ev_ebitda: v })}
            guardrailText="영상센터 사업 EV/EBITDA 12-18x"
          />
        </div>
      </div>

      <button
        style={{
          ...styles.runBtn,
          ...(valStore.loading || !simResult ? styles.runBtnDisabled : {}),
        }}
        disabled={valStore.loading || !simResult}
        onClick={handleRun}
      >
        {valStore.loading ? '산출 중...' : '밸류에이션 산출'}
      </button>

      {error && <div style={styles.error}>{error}</div>}

      <div style={styles.grid}>
        <SOTPWaterfall sotp={currentResult?.sotp ?? null} />
        <DCFTable dcf={currentResult?.dcf ?? null} />
      </div>

      {(bearResult || baseResult || bullResult) && (
        <TargetPriceBar
          bear={bearResult?.sotp.target_price ?? 9000}
          base={baseResult?.sotp.target_price ?? 14000}
          bull={bullResult?.sotp.target_price ?? 21000}
          currentPrice={12500}
        />
      )}

      <div style={{ marginTop: 20 }}>
        <AirsBenchmark />
      </div>
    </div>
  );
}
