interface Props {
  label: string;
  options: { value: string; label: string }[];
  value: string;
  onChange: (value: string) => void;
}

const selectStyle: React.CSSProperties = {
  background: '#1c1f26',
  color: '#e1e4e8',
  border: '1px solid #30363d',
  borderRadius: 6,
  padding: '6px 12px',
  fontSize: 13,
  outline: 'none',
  cursor: 'pointer',
};

const labelStyle: React.CSSProperties = {
  fontSize: 12,
  color: '#8b949e',
  marginBottom: 4,
};

export default function DomainTagFilter({ label, options, value, onChange }: Props) {
  return (
    <div>
      <div style={labelStyle}>{label}</div>
      <select
        style={selectStyle}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </div>
  );
}
