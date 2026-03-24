import { NavLink } from 'react-router-dom';

const links = [
  { to: '/', label: '대시보드' },
  { to: '/disclosures', label: '공시 탐색기' },
  { to: '/simulation', label: '시뮬레이션' },
  { to: '/valuation', label: '밸류에이션' },
  { to: '/events', label: '이벤트 트래커' },
];

const styles: Record<string, React.CSSProperties> = {
  sidebar: {
    width: 200,
    position: 'fixed',
    top: 0,
    left: 0,
    bottom: 0,
    background: '#1c1f26',
    borderRight: '1px solid #30363d',
    display: 'flex',
    flexDirection: 'column',
    padding: '16px 0',
  },
  logo: {
    padding: '8px 16px 24px',
    fontSize: 14,
    fontWeight: 700,
    color: '#58a6ff',
  },
  link: {
    display: 'block',
    padding: '10px 20px',
    color: '#8b949e',
    textDecoration: 'none',
    fontSize: 14,
    borderLeft: '3px solid transparent',
    transition: 'all 0.15s',
  },
  activeLink: {
    color: '#e1e4e8',
    borderLeftColor: '#58a6ff',
    background: 'rgba(88,166,255,0.08)',
  },
};

export default function Sidebar() {
  return (
    <nav style={styles.sidebar}>
      <div style={styles.logo}>SGH Valuation</div>
      {links.map((l) => (
        <NavLink
          key={l.to}
          to={l.to}
          end={l.to === '/'}
          style={({ isActive }) => ({
            ...styles.link,
            ...(isActive ? styles.activeLink : {}),
          })}
        >
          {l.label}
        </NavLink>
      ))}
    </nav>
  );
}
