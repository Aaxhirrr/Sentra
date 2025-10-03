import { NavLink, Outlet } from 'react-router-dom'
import { useStatus } from '../hooks/useInvestigation'

const navItems = [
  { label: 'WarRoom', to: '/' },
  { label: 'Timeline', to: '/timeline' },
  { label: 'Atlas', to: '/atlas' },
  { label: 'Report', to: '/report' },
  { label: 'Pitch Mode', to: '/pitch' },
]

export function AppShell() {
  const { data: status } = useStatus()

  return (
    <div className="app-shell">
      <header className="shell-header">
        <div className="brand">
          <span>WidgetCo</span>
          <span>Incident WarRoom</span>
        </div>
        <nav className="primary-nav">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} className={({ isActive }) => (isActive ? 'active' : '')}>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="status-chip">
          <span>Events:</span>
          <strong>{status?.events ?? '—'}</strong>
        </div>
      </header>
      <main className="shell-main">
        <Outlet />
      </main>
    </div>
  )
}
