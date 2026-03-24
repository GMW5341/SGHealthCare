import { useSimulationStore } from '../../stores/simulationStore';
import GuardrailSlider from './GuardrailSlider';

interface Props {
  onAskAI?: (variable: string) => void;
}

export default function SWModelTab({ onAskAI }: Props) {
  const sw = useSimulationStore((s) => s.sw);
  const updateSW = useSimulationStore((s) => s.updateSW);

  return (
    <div>
      <GuardrailSlider
        label="FDA 승인 확률"
        variable="fda_approval_probability"
        min={0}
        max={100}
        value={Math.round(sw.fda_approval_probability * 100)}
        unit="%"
        onChange={(v) => updateSW({ fda_approval_probability: v / 100 })}
        guardrailText="510(k) 경로 기준. 유사 AI SW 승인률 약 70-85%."
        onAskAI={onAskAI ? () => onAskAI('fda_approval_probability') : undefined}
      />
      <GuardrailSlider
        label="현재 설치 기관 수"
        variable="current_installations"
        min={10}
        max={100}
        value={sw.current_installations}
        onChange={(v) => updateSW({ current_installations: v })}
        guardrailText="2024년 기준 국내 약 30개 기관 설치 추정."
        onAskAI={onAskAI ? () => onAskAI('current_installations') : undefined}
      />
      <GuardrailSlider
        label="FDA 후 연간 신규 설치"
        variable="post_fda_annual_new"
        min={10}
        max={100}
        value={sw.post_fda_annual_new}
        onChange={(v) => updateSW({ post_fda_annual_new: v })}
        guardrailText="FDA 승인 후 북미 시장 진입 시 연 30-50개 추가 설치 예상."
        onAskAI={onAskAI ? () => onAskAI('post_fda_annual_new') : undefined}
      />
      <GuardrailSlider
        label="기관당 연간 라이선스"
        variable="annual_license_fee"
        min={10}
        max={100}
        value={sw.annual_license_fee}
        unit="백만원"
        onChange={(v) => updateSW({ annual_license_fee: v })}
        guardrailText="SaaS 모델 기준 기관당 연 2,000-5,000만원 수준."
        onAskAI={onAskAI ? () => onAskAI('annual_license_fee') : undefined}
      />
      <GuardrailSlider
        label="자사 MRI 번들 비중"
        variable="hw_bundle_ratio"
        min={30}
        max={100}
        value={Math.round(sw.hw_bundle_ratio * 100)}
        unit="%"
        onChange={(v) => updateSW({ hw_bundle_ratio: v / 100 })}
        guardrailText="자사 MRI와 IAI 번들 판매 비중. 현재 약 70% 수준."
        onAskAI={onAskAI ? () => onAskAI('hw_bundle_ratio') : undefined}
      />
      <GuardrailSlider
        label="빅3 TAM 잠식률"
        variable="big3_tam_erosion"
        min={20}
        max={80}
        value={Math.round(sw.big3_tam_erosion * 100)}
        unit="%"
        onChange={(v) => updateSW({ big3_tam_erosion: v / 100 })}
        guardrailText="GE·Siemens·Philips MRI에 호환 가능 시 TAM 확대 효과."
        onAskAI={onAskAI ? () => onAskAI('big3_tam_erosion') : undefined}
      />
    </div>
  );
}
