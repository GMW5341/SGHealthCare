import * as ToggleGroup from '@radix-ui/react-toggle-group';
import type { ScenarioName } from '../../types';
import { useSimulationStore } from '../../stores/simulationStore';

const styles: Record<string, React.CSSProperties> = {
  root: {
    display: 'inline-flex',
    borderRadius: 6,
    overflow: 'hidden',
    border: '1px solid #30363d',
  },
  item: {
    padding: '8px 20px',
    fontSize: 13,
    fontWeight: 600,
    cursor: 'pointer',
    background: '#1c1f26',
    color: '#8b949e',
    border: 'none',
    outline: 'none',
    transition: 'all 0.15s',
  },
};

const SCENARIO_STYLES: Record<ScenarioName, { bg: string; color: string }> = {
  bull: { bg: '#3fb95022', color: '#3fb950' },
  base: { bg: '#58a6ff22', color: '#58a6ff' },
  bear: { bg: '#f8514922', color: '#f85149' },
};

export default function ScenarioToggle() {
  const scenario = useSimulationStore((s) => s.scenario);
  const loadScenarioPreset = useSimulationStore((s) => s.loadScenarioPreset);

  return (
    <ToggleGroup.Root
      type="single"
      value={scenario}
      onValueChange={(val) => {
        if (val) loadScenarioPreset(val as ScenarioName);
      }}
      style={styles.root}
    >
      {(['bull', 'base', 'bear'] as ScenarioName[]).map((s) => {
        const isActive = scenario === s;
        const sc = SCENARIO_STYLES[s];
        return (
          <ToggleGroup.Item
            key={s}
            value={s}
            style={{
              ...styles.item,
              ...(isActive ? { background: sc.bg, color: sc.color } : {}),
            }}
          >
            {s === 'bull' ? 'Bull' : s === 'base' ? 'Base' : 'Bear'}
          </ToggleGroup.Item>
        );
      })}
    </ToggleGroup.Root>
  );
}
