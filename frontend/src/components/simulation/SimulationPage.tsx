import { useState } from 'react';
import * as Tabs from '@radix-ui/react-tabs';
import { useSimulationStore } from '../../stores/simulationStore';
import { simulate } from '../../api/client';
import ScenarioToggle from './ScenarioToggle';
import HWModelTab from './HWModelTab';
import SWModelTab from './SWModelTab';
import CenterModelTab from './CenterModelTab';
import AIChatPanel from '../guardrail/AIChatPanel';

const styles: Record<string, React.CSSProperties> = {
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  layout: {
    display: 'grid',
    gridTemplateColumns: '1fr 320px',
    gap: 20,
  },
  tabsList: {
    display: 'flex',
    borderBottom: '1px solid #30363d',
    marginBottom: 20,
  },
  tabTrigger: {
    padding: '10px 20px',
    fontSize: 13,
    fontWeight: 500,
    color: '#8b949e',
    background: 'transparent',
    border: 'none',
    borderBottom: '2px solid transparent',
    cursor: 'pointer',
    outline: 'none',
    transition: 'all 0.15s',
  },
  tabTriggerActive: {
    color: '#58a6ff',
    borderBottomColor: '#58a6ff',
  },
  resultPanel: {
    background: '#1c1f26',
    borderRadius: 8,
    padding: 20,
    border: '1px solid #30363d',
    height: 'fit-content',
    position: 'sticky' as const,
    top: 20,
  },
  resultRow: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '8px 0',
    borderBottom: '1px solid #21262d',
    fontSize: 13,
  },
  resultLabel: {
    color: '#8b949e',
  },
  resultValue: {
    color: '#e1e4e8',
    fontWeight: 600,
  },
  runBtn: {
    width: '100%',
    padding: '12px 0',
    fontSize: 14,
    fontWeight: 700,
    color: '#ffffff',
    background: '#58a6ff',
    border: 'none',
    borderRadius: 6,
    cursor: 'pointer',
    marginTop: 16,
  },
  runBtnDisabled: {
    opacity: 0.5,
    cursor: 'not-allowed',
  },
  aiBtn: {
    padding: '8px 16px',
    fontSize: 13,
    color: '#58a6ff',
    background: '#58a6ff18',
    border: '1px solid #58a6ff44',
    borderRadius: 6,
    cursor: 'pointer',
    marginLeft: 12,
  },
  error: {
    color: '#f85149',
    fontSize: 13,
    marginTop: 8,
  },
};

function formatBillion(n: number): string {
  return `${(n / 100).toFixed(0)}억원`;
}

export default function SimulationPage() {
  const store = useSimulationStore();
  const [activeTab, setActiveTab] = useState('hw');
  const [chatOpen, setChatOpen] = useState(false);
  const [chatVariable, setChatVariable] = useState('');
  const [error, setError] = useState('');

  const handleRun = async () => {
    store.setLoading(true);
    setError('');
    try {
      const result = await simulate({
        scenario: store.scenario,
        hw: store.hw,
        sw: store.sw,
        center: store.center,
        financial: store.financial,
      });
      store.setResult(result);
    } catch (e: any) {
      setError(e.message || '시뮬레이션 실행 중 오류가 발생했습니다.');
      store.setResult(null);
    } finally {
      store.setLoading(false);
    }
  };

  const handleAskAI = (variable: string) => {
    setChatVariable(variable);
    setChatOpen(true);
  };

  const r = store.result;

  return (
    <div>
      <div style={styles.header}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <h2 style={{ margin: 0, fontSize: 20, fontWeight: 600 }}>시뮬레이션</h2>
          <ScenarioToggle />
        </div>
        <button style={styles.aiBtn} onClick={() => setChatOpen(!chatOpen)}>
          AI에게 물어보기
        </button>
      </div>

      <div style={styles.layout}>
        <div>
          <Tabs.Root value={activeTab} onValueChange={setActiveTab}>
            <Tabs.List style={styles.tabsList}>
              {[
                { value: 'hw', label: 'HW 수출' },
                { value: 'sw', label: 'AI SW (IAI)' },
                { value: 'center', label: '서울메디컬센터' },
              ].map((t) => (
                <Tabs.Trigger
                  key={t.value}
                  value={t.value}
                  style={{
                    ...styles.tabTrigger,
                    ...(activeTab === t.value ? styles.tabTriggerActive : {}),
                  }}
                >
                  {t.label}
                </Tabs.Trigger>
              ))}
            </Tabs.List>
            <Tabs.Content value="hw">
              <HWModelTab onAskAI={handleAskAI} />
            </Tabs.Content>
            <Tabs.Content value="sw">
              <SWModelTab onAskAI={handleAskAI} />
            </Tabs.Content>
            <Tabs.Content value="center">
              <CenterModelTab onAskAI={handleAskAI} />
            </Tabs.Content>
          </Tabs.Root>
        </div>

        <div style={styles.resultPanel}>
          <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>시뮬레이션 결과</h3>
          {r ? (
            <>
              <div style={styles.resultRow}>
                <span style={styles.resultLabel}>HW 매출</span>
                <span style={styles.resultValue}>{formatBillion(r.hw_revenue)}</span>
              </div>
              <div style={styles.resultRow}>
                <span style={styles.resultLabel}>SW 매출</span>
                <span style={styles.resultValue}>{formatBillion(r.sw_revenue)}</span>
              </div>
              <div style={styles.resultRow}>
                <span style={styles.resultLabel}>센터 매출</span>
                <span style={styles.resultValue}>{formatBillion(r.center_revenue)}</span>
              </div>
              <div style={{ ...styles.resultRow, borderBottom: '2px solid #30363d' }}>
                <span style={{ ...styles.resultLabel, fontWeight: 600, color: '#e1e4e8' }}>총매출</span>
                <span style={{ ...styles.resultValue, color: '#58a6ff', fontSize: 15 }}>
                  {formatBillion(r.total_revenue)}
                </span>
              </div>
              <div style={styles.resultRow}>
                <span style={styles.resultLabel}>영업이익</span>
                <span style={styles.resultValue}>{formatBillion(r.op_income)}</span>
              </div>
              <div style={styles.resultRow}>
                <span style={styles.resultLabel}>EBITDA</span>
                <span style={styles.resultValue}>{formatBillion(r.ebitda)}</span>
              </div>
              <div style={{ ...styles.resultRow, borderBottom: 'none' }}>
                <span style={styles.resultLabel}>EPS</span>
                <span style={styles.resultValue}>{r.eps.toLocaleString()}원</span>
              </div>
            </>
          ) : (
            <div style={{ color: '#8b949e', fontSize: 13, textAlign: 'center', padding: 20 }}>
              시뮬레이션을 실행하면 결과가 표시됩니다.
            </div>
          )}
          <button
            style={{
              ...styles.runBtn,
              ...(store.loading ? styles.runBtnDisabled : {}),
            }}
            disabled={store.loading}
            onClick={handleRun}
          >
            {store.loading ? '실행 중...' : '시뮬레이션 실행'}
          </button>
          {error && <div style={styles.error}>{error}</div>}
        </div>
      </div>

      {chatOpen && (
        <AIChatPanel
          variable={chatVariable}
          onClose={() => setChatOpen(false)}
        />
      )}
    </div>
  );
}
