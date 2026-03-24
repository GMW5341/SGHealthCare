import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import type { SOTPResult } from '../../types';

interface Props {
  sotp: SOTPResult | null;
}

const card: React.CSSProperties = {
  background: '#1c1f26',
  borderRadius: 8,
  padding: 20,
  border: '1px solid #30363d',
};

const COLORS: Record<string, string> = {
  'HW EV': '#58a6ff',
  'SW EV': '#3fb950',
  'Center EV': '#d29922',
  '순현금': '#8b949e',
  'Total EV': '#f0f6fc',
};

function formatBillion(n: number): string {
  return `${(n / 100).toFixed(0)}억`;
}

export default function SOTPWaterfall({ sotp }: Props) {
  const placeholder: SOTPResult = {
    hw_ev: 18000,
    sw_ev: 3000,
    center_ev: 4000,
    net_cash: 5000,
    total_ev: 30000,
    equity_value: 30000,
    target_price: 14600,
  };

  const d = sotp ?? placeholder;

  // Waterfall simulation using stacked bars
  const data = [
    { name: 'HW EV', value: d.hw_ev, base: 0 },
    { name: 'SW EV', value: d.sw_ev, base: d.hw_ev },
    { name: 'Center EV', value: d.center_ev, base: d.hw_ev + d.sw_ev },
    { name: '순현금', value: d.net_cash, base: d.hw_ev + d.sw_ev + d.center_ev },
    { name: 'Total EV', value: d.total_ev, base: 0 },
  ];

  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>SOTP 밸류에이션</h3>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
          <XAxis dataKey="name" tick={{ fill: '#8b949e', fontSize: 11 }} />
          <YAxis
            tick={{ fill: '#8b949e', fontSize: 11 }}
            tickFormatter={(v) => `${(v / 100).toFixed(0)}억`}
          />
          <Tooltip
            contentStyle={{ background: '#1c1f26', border: '1px solid #30363d', borderRadius: 6 }}
            labelStyle={{ color: '#e1e4e8' }}
            formatter={(val: number) => [formatBillion(val), '']}
          />
          {/* Invisible base bar */}
          <Bar dataKey="base" stackId="stack" fill="transparent" />
          {/* Visible value bar */}
          <Bar dataKey="value" stackId="stack" radius={[4, 4, 0, 0]}>
            {data.map((entry, idx) => (
              <Cell key={idx} fill={COLORS[entry.name] || '#58a6ff'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      {sotp && (
        <div style={{ textAlign: 'center', marginTop: 12 }}>
          <span style={{ fontSize: 13, color: '#8b949e' }}>목표주가: </span>
          <span style={{ fontSize: 16, fontWeight: 700, color: '#58a6ff' }}>
            {sotp.target_price.toLocaleString()}원
          </span>
        </div>
      )}
    </div>
  );
}
