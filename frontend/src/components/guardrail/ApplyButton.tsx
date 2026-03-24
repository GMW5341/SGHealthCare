interface Props {
  low: number;
  high: number;
  unit: string;
  onApply: (value: number) => void;
}

const btnStyle: React.CSSProperties = {
  width: '100%',
  padding: '10px 0',
  fontSize: 13,
  fontWeight: 600,
  color: '#ffffff',
  background: '#3fb950',
  border: 'none',
  borderRadius: 6,
  cursor: 'pointer',
  marginTop: 12,
};

const rangeStyle: React.CSSProperties = {
  fontSize: 12,
  color: '#8b949e',
  textAlign: 'center' as const,
  marginTop: 8,
};

export default function ApplyButton({ low, high, unit, onApply }: Props) {
  const midpoint = Math.round((low + high) / 2);

  return (
    <div>
      <div style={rangeStyle}>
        추천 범위: {low.toLocaleString()} ~ {high.toLocaleString()} {unit}
      </div>
      <button style={btnStyle} onClick={() => onApply(midpoint)}>
        추천값 적용 ({midpoint.toLocaleString()} {unit})
      </button>
    </div>
  );
}
