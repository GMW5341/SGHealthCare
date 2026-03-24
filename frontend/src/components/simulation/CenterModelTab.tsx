import { useState } from 'react';
import { useSimulationStore } from '../../stores/simulationStore';
import type { CenterInput } from '../../types';
import GuardrailSlider from './GuardrailSlider';

interface Props {
  onAskAI?: (variable: string) => void;
}

const card: React.CSSProperties = {
  background: '#1c1f26',
  borderRadius: 8,
  padding: 16,
  border: '1px solid #30363d',
  marginBottom: 16,
};

const inputStyle: React.CSSProperties = {
  background: '#0f1117',
  border: '1px solid #30363d',
  borderRadius: 4,
  padding: '6px 10px',
  color: '#e1e4e8',
  fontSize: 13,
  width: '100%',
  outline: 'none',
};

const btnStyle: React.CSSProperties = {
  background: '#58a6ff22',
  color: '#58a6ff',
  border: '1px solid #58a6ff44',
  borderRadius: 6,
  padding: '8px 16px',
  fontSize: 13,
  fontWeight: 600,
  cursor: 'pointer',
  marginBottom: 20,
};

const removeBtnStyle: React.CSSProperties = {
  background: '#f8514922',
  color: '#f85149',
  border: '1px solid #f8514944',
  borderRadius: 4,
  padding: '4px 10px',
  fontSize: 11,
  cursor: 'pointer',
};

export default function CenterModelTab({ onAskAI }: Props) {
  const center = useSimulationStore((s) => s.center);
  const updateCenter = useSimulationStore((s) => s.updateCenter);

  const addCenter = () => {
    const newCenter: CenterInput = {
      name: `${center.centers.length + 1}호점`,
      opened_date: '2026-06-01',
      monthly_cases: 300,
      rev_per_case: 0.15,
    };
    updateCenter({ centers: [...center.centers, newCenter] });
  };

  const removeCenter = (idx: number) => {
    updateCenter({ centers: center.centers.filter((_, i) => i !== idx) });
  };

  const updateCenterItem = (idx: number, patch: Partial<CenterInput>) => {
    const updated = center.centers.map((c, i) =>
      i === idx ? { ...c, ...patch } : c
    );
    updateCenter({ centers: updated });
  };

  return (
    <div>
      <h4 style={{ color: '#e1e4e8', fontSize: 14, marginBottom: 12 }}>센터 목록</h4>
      {center.centers.map((c, idx) => (
        <div key={idx} style={card}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <span style={{ fontSize: 13, fontWeight: 600, color: '#e1e4e8' }}>{c.name}</span>
            {center.centers.length > 1 && (
              <button style={removeBtnStyle} onClick={() => removeCenter(idx)}>삭제</button>
            )}
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
            <div>
              <label style={{ fontSize: 11, color: '#8b949e', display: 'block', marginBottom: 4 }}>센터명</label>
              <input
                style={inputStyle}
                value={c.name}
                onChange={(e) => updateCenterItem(idx, { name: e.target.value })}
              />
            </div>
            <div>
              <label style={{ fontSize: 11, color: '#8b949e', display: 'block', marginBottom: 4 }}>개원일</label>
              <input
                style={inputStyle}
                type="date"
                value={c.opened_date}
                onChange={(e) => updateCenterItem(idx, { opened_date: e.target.value })}
              />
            </div>
            <div>
              <label style={{ fontSize: 11, color: '#8b949e', display: 'block', marginBottom: 4 }}>월간 검사 건수</label>
              <input
                style={inputStyle}
                type="number"
                value={c.monthly_cases}
                onChange={(e) => updateCenterItem(idx, { monthly_cases: Number(e.target.value) })}
              />
            </div>
            <div>
              <label style={{ fontSize: 11, color: '#8b949e', display: 'block', marginBottom: 4 }}>건당 매출 (백만원)</label>
              <input
                style={inputStyle}
                type="number"
                step={0.01}
                value={c.rev_per_case}
                onChange={(e) => updateCenterItem(idx, { rev_per_case: Number(e.target.value) })}
              />
            </div>
          </div>
        </div>
      ))}

      <button style={btnStyle} onClick={addCenter}>+ 센터 추가</button>

      <GuardrailSlider
        label="센터당 장비 공급 매출"
        variable="equipment_supply_rev_per_center"
        min={1000}
        max={5000}
        step={100}
        value={center.equipment_supply_rev_per_center}
        unit="백만원"
        onChange={(v) => updateCenter({ equipment_supply_rev_per_center: v })}
        guardrailText="센터 개원 시 MRI·CT 등 장비 공급 매출. 통상 20-50억 수준."
        onAskAI={onAskAI ? () => onAskAI('equipment_supply_rev_per_center') : undefined}
      />
      <GuardrailSlider
        label="BEP 도달 기간"
        variable="ramp_months"
        min={6}
        max={24}
        value={center.ramp_months}
        unit="개월"
        onChange={(v) => updateCenter({ ramp_months: v })}
        guardrailText="영상센터 BEP 통상 12-18개월. 입지·마케팅에 따라 상이."
        onAskAI={onAskAI ? () => onAskAI('ramp_months') : undefined}
      />
    </div>
  );
}
