import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import type { Financial } from '../../types';

interface Props {
  financials: Financial[];
}

const card: React.CSSProperties = {
  background: '#1c1f26',
  borderRadius: 8,
  padding: 20,
  border: '1px solid #30363d',
};

const PLACEHOLDER: { period: string; revenue: number }[] = [
  { period: '2023 Q1', revenue: 120 },
  { period: '2023 Q2', revenue: 135 },
  { period: '2023 Q3', revenue: 148 },
  { period: '2023 Q4', revenue: 162 },
  { period: '2024 Q1', revenue: 155 },
  { period: '2024 Q2', revenue: 170 },
  { period: '2024 Q3', revenue: 185 },
  { period: '2024 Q4', revenue: 198 },
];

export default function QuarterlyRevenueChart({ financials }: Props) {
  const data =
    financials.length > 0
      ? financials.map((f) => ({ period: f.period, revenue: Math.round(f.revenue / 1e8) }))
      : PLACEHOLDER;

  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>분기별 매출 (억원)</h3>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#21262d" />
          <XAxis dataKey="period" tick={{ fill: '#8b949e', fontSize: 11 }} />
          <YAxis tick={{ fill: '#8b949e', fontSize: 11 }} />
          <Tooltip
            contentStyle={{ background: '#1c1f26', border: '1px solid #30363d', borderRadius: 6 }}
            labelStyle={{ color: '#e1e4e8' }}
            itemStyle={{ color: '#58a6ff' }}
          />
          <Bar dataKey="revenue" fill="#58a6ff" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
