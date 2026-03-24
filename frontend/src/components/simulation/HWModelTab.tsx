import { useSimulationStore } from '../../stores/simulationStore';
import GuardrailSlider from './GuardrailSlider';

interface Props {
  onAskAI?: (variable: string) => void;
}

export default function HWModelTab({ onAskAI }: Props) {
  const hw = useSimulationStore((s) => s.hw);
  const updateHW = useSimulationStore((s) => s.updateHW);

  const getProduct = (type: string) =>
    hw.products.find((p) => p.product_type === type);

  const updateProduct = (type: string, field: 'units' | 'asp', value: number) => {
    const updated = hw.products.map((p) =>
      p.product_type === type ? { ...p, [field]: value } : p
    );
    updateHW({ products: updated });
  };

  const xray = getProduct('XRAY');
  const ct = getProduct('CT');
  const mri = getProduct('MRI');

  return (
    <div>
      <GuardrailSlider
        label="X-ray 연간 판매 대수"
        variable="xray_units"
        min={200}
        max={500}
        value={xray?.units ?? 350}
        onChange={(v) => updateProduct('XRAY', 'units', v)}
        guardrailText="2023년 실적 약 320대 기준. 이천 공장 캐파 확장 시 최대 500대 가능."
        onAskAI={onAskAI ? () => onAskAI('xray_units') : undefined}
      />
      <GuardrailSlider
        label="CT 연간 판매 대수"
        variable="ct_units"
        min={10}
        max={80}
        value={ct?.units ?? 30}
        onChange={(v) => updateProduct('CT', 'units', v)}
        guardrailText="2024년 예상 30대 수준. 중앙아시아 수출 확대 시 증가 가능."
        onAskAI={onAskAI ? () => onAskAI('ct_units') : undefined}
      />
      <GuardrailSlider
        label="MRI 연간 판매 대수"
        variable="mri_units"
        min={5}
        max={50}
        value={mri?.units ?? 20}
        onChange={(v) => updateProduct('MRI', 'units', v)}
        guardrailText="자체 MRI 라인업 확대 중. IAI 번들 효과로 증가 예상."
        onAskAI={onAskAI ? () => onAskAI('mri_units') : undefined}
      />
      <GuardrailSlider
        label="MRI ASP"
        variable="mri_asp"
        min={300}
        max={600}
        value={mri?.asp ?? 450}
        unit="백만원"
        onChange={(v) => updateProduct('MRI', 'asp', v)}
        guardrailText="1.5T 기준 약 4억, 3T 진입 시 6억 이상 가능."
        onAskAI={onAskAI ? () => onAskAI('mri_asp') : undefined}
      />
      <GuardrailSlider
        label="해외 매출 비중"
        variable="overseas_ratio"
        min={50}
        max={95}
        value={Math.round(hw.overseas_ratio * 100)}
        unit="%"
        onChange={(v) => updateHW({ overseas_ratio: v / 100 })}
        guardrailText="2023년 해외 비중 약 78%. 중앙아시아·남미 확대로 증가 추세."
        onAskAI={onAskAI ? () => onAskAI('overseas_ratio') : undefined}
      />
      <GuardrailSlider
        label="이천 공장 캐파 상한"
        variable="capacity_limit"
        min={20000}
        max={80000}
        step={1000}
        value={hw.capacity_limit}
        unit="백만원"
        onChange={(v) => updateHW({ capacity_limit: v })}
        guardrailText="현재 약 500억 수준. 증설 계획에 따라 800억까지 확장 가능."
        onAskAI={onAskAI ? () => onAskAI('capacity_limit') : undefined}
      />
    </div>
  );
}
