import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

const styles: Record<string, React.CSSProperties> = {
  wrapper: {
    display: 'flex',
    minHeight: '100vh',
    background: '#0f1117',
    color: '#e1e4e8',
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  },
  main: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    marginLeft: 200,
  },
  header: {
    padding: '16px 24px',
    borderBottom: '1px solid #30363d',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: 700,
    color: '#e1e4e8',
  },
  headerSub: {
    fontSize: 14,
    color: '#8b949e',
  },
  content: {
    flex: 1,
    padding: 24,
    overflowY: 'auto' as const,
  },
  footer: {
    padding: '12px 24px',
    borderTop: '1px solid #30363d',
    fontSize: 12,
    color: '#8b949e',
    textAlign: 'center' as const,
  },
};

export default function AppShell() {
  return (
    <div style={styles.wrapper}>
      <Sidebar />
      <div style={styles.main}>
        <header style={styles.header}>
          <span style={styles.headerTitle}>SG Healthcare Valuation Engine</span>
          <span style={styles.headerSub}>에스지헬스케어 (398120)</span>
        </header>
        <main style={styles.content}>
          <Outlet />
        </main>
        <footer style={styles.footer}>
          본 앱은 투자 자문이 아닙니다. 투자 판단의 최종 책임은 사용자에게 있습니다.
        </footer>
      </div>
    </div>
  );
}
