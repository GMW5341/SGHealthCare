import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const DATA = [
  { name: 'HW (의료기기)', value: 75 },
  { name: 'SW (IAI)', value: 5 },
  { name: 'Center', value: 20 },
];

const COLORS = ['#58a6ff', '#3fb950', '#d29922'];

const card: React.CSSProperties = {
  background: '#1c1f26',
  borderRadius: 8,
  padding: 20,
  border: '1px solid #30363d',
};

export default function BusinessUnitDonut() {
  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 15, color: '#e1e4e8' }}>사업부 매출 비중 (추정)</h3>
      <ResponsiveContainer width="100%" height={220}>
        <PieChart>
          <Pie
            data={DATA}
            cx="50%"
            cy="50%"
            innerRadius={55}
            outerRadius={85}
            dataKey="value"
            paddingAngle={3}
          >
            {DATA.map((_, i) => (
              <Cell key={i} fill={COLORS[i]} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{ background: '#1c1f26', border: '1px solid #30363d', borderRadius: 6 }}
            itemStyle={{ color: '#e1e4e8' }}
          />
          <Legend
            wrapperStyle={{ fontSize: 12, color: '#8b949e' }}
            formatter={(val) => <span style={{ color: '#e1e4e8' }}>{val}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
