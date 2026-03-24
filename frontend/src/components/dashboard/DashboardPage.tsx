import { useEffect, useState } from 'react';
import type { Financial } from '../../types';
import { getFinancials } from '../../api/client';
import MarketCapCard from './MarketCapCard';
import QuarterlyRevenueChart from './QuarterlyRevenueChart';
import BusinessUnitDonut from './BusinessUnitDonut';
import DisclosureFeed from './DisclosureFeed';

const styles: Record<string, React.CSSProperties> = {
  grid: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: 20,
  },
};

export default function DashboardPage() {
  const [financials, setFinancials] = useState<Financial[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getFinancials()
      .then(setFinancials)
      .catch(() => setFinancials([]))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div style={{ color: '#8b949e', padding: 40, textAlign: 'center' }}>로딩 중...</div>;
  }

  return (
    <div>
      <h2 style={{ margin: '0 0 20px', fontSize: 20, fontWeight: 600 }}>대시보드</h2>
      <div style={styles.grid}>
        <MarketCapCard />
        <QuarterlyRevenueChart financials={financials} />
        <BusinessUnitDonut />
        <DisclosureFeed />
      </div>
    </div>
  );
}
