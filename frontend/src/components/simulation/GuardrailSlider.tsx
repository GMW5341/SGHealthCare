import React from 'react';
import * as Slider from '@radix-ui/react-slider';
import * as Tooltip from '@radix-ui/react-tooltip';

interface Props {
  label: string;
  variable: string;
  min: number;
  max: number;
  step?: number;
  value: number;
  unit?: string;
  onChange: (v: number) => void;
  guardrailText?: string;
  onAskAI?: () => void;
}

const styles: Record<string, React.CSSProperties> = {
  wrapper: {
    marginBottom: 20,
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  labelRow: {
    display: 'flex',
    alignItems: 'center',
    gap: 6,
  },
  label: {
    fontSize: 13,
    color: '#e1e4e8',
    fontWeight: 500,
  },
  infoIcon: {
    fontSize: 13,
    color: '#8b949e',
    cursor: 'pointer',
  },
  valueDisplay: {
    fontSize: 13,
    color: '#58a6ff',
    fontWeight: 600,
  },
  sliderRoot: {
    position: 'relative' as const,
    display: 'flex',
    alignItems: 'center',
    width: '100%',
    height: 20,
    userSelect: 'none' as const,
    touchAction: 'none',
  },
  sliderTrack: {
    position: 'relative' as const,
    flexGrow: 1,
    height: 4,
    borderRadius: 2,
    background: '#333',
  },
  sliderRange: {
    position: 'absolute' as const,
    height: '100%',
    borderRadius: 2,
    background: '#58a6ff',
  },
  sliderThumb: {
    display: 'block',
    width: 16,
    height: 16,
    borderRadius: '50%',
    background: '#58a6ff',
    border: '2px solid #0f1117',
    cursor: 'pointer',
    outline: 'none',
  },
  askBtn: {
    fontSize: 11,
    color: '#58a6ff',
    background: 'transparent',
    border: '1px solid #58a6ff44',
    borderRadius: 4,
    padding: '2px 8px',
    cursor: 'pointer',
    marginLeft: 8,
  },
  tooltipContent: {
    background: '#1c1f26',
    border: '1px solid #30363d',
    borderRadius: 6,
    padding: '8px 12px',
    fontSize: 12,
    color: '#e1e4e8',
    maxWidth: 280,
    lineHeight: 1.5,
  },
  tooltipArrow: {
    fill: '#30363d',
  },
  rangeLabels: {
    display: 'flex',
    justifyContent: 'space-between',
    fontSize: 11,
    color: '#8b949e',
    marginTop: 4,
  },
};

export default function GuardrailSlider({
  label,
  variable,
  min,
  max,
  step = 1,
  value,
  unit = '',
  onChange,
  guardrailText,
  onAskAI,
}: Props) {
  return (
    <div style={styles.wrapper}>
      <div style={styles.header}>
        <div style={styles.labelRow}>
          <span style={styles.label}>{label}</span>
          {guardrailText && (
            <Tooltip.Provider delayDuration={200}>
              <Tooltip.Root>
                <Tooltip.Trigger asChild>
                  <span style={styles.infoIcon}>ⓘ</span>
                </Tooltip.Trigger>
                <Tooltip.Portal>
                  <Tooltip.Content sideOffset={5} style={styles.tooltipContent}>
                    {guardrailText}
                    <Tooltip.Arrow style={styles.tooltipArrow} />
                  </Tooltip.Content>
                </Tooltip.Portal>
              </Tooltip.Root>
            </Tooltip.Provider>
          )}
          {onAskAI && (
            <button style={styles.askBtn} onClick={onAskAI}>
              AI에게 물어보기
            </button>
          )}
        </div>
        <span style={styles.valueDisplay}>
          {value.toLocaleString()}{unit && ` ${unit}`}
        </span>
      </div>
      <Slider.Root
        style={styles.sliderRoot}
        min={min}
        max={max}
        step={step}
        value={[value]}
        onValueChange={([v]) => onChange(v)}
      >
        <Slider.Track style={styles.sliderTrack}>
          <Slider.Range style={styles.sliderRange} />
        </Slider.Track>
        <Slider.Thumb style={styles.sliderThumb} />
      </Slider.Root>
      <div style={styles.rangeLabels}>
        <span>{min.toLocaleString()}{unit && ` ${unit}`}</span>
        <span>{max.toLocaleString()}{unit && ` ${unit}`}</span>
      </div>
    </div>
  );
}
