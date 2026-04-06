import { useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, BookOpen, Swords, GitBranch,
  BarChart3, Wrench, ChevronLeft, ChevronRight, Skull
} from 'lucide-react'

const navItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/paths', label: 'Learning Paths', icon: BookOpen },
  { path: '/practice', label: 'Practice', icon: Swords },
  { path: '/skill-tree', label: 'Skill Tree', icon: GitBranch },
  { path: '/stats', label: 'Statistics', icon: BarChart3 },
  { path: '/toolbox', label: 'Toolbox', icon: Wrench },
]

export function MainLayout({ children }: { children: React.ReactNode }) {
  const [collapsed, setCollapsed] = useState(false)
  const location = useLocation()

  const pageTitle = navItems.find(n => n.path === location.pathname)?.label || 'IoT-PWN Tracker'

  return (
    <div className="flex h-screen overflow-hidden" style={{ backgroundColor: '#0a0e17' }}>
      {/* Sidebar */}
      <aside
        className={`flex flex-col border-r border-border/50 transition-all duration-300 ease-in-out ${
          collapsed ? 'w-16' : 'w-56'
        }`}
        style={{ backgroundColor: 'rgba(17, 24, 39, 0.6)', backdropFilter: 'blur(12px)' }}
      >
        {/* Logo */}
        <div className="flex items-center gap-2 px-4 h-14 border-b border-border/50">
          <Skull className="h-6 w-6 shrink-0" style={{ color: 'var(--neon-green)' }} />
          {!collapsed && (
            <span className="font-bold text-sm tracking-wider neon-text-green">
              IoT-PWN
            </span>
          )}
        </div>

        {/* Nav */}
        <nav className="flex-1 py-4 space-y-1 px-2">
          {navItems.map(item => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-md text-sm transition-all duration-200 group ${
                  isActive
                    ? 'neon-border-blue border'
                    : 'hover:bg-muted/50 border border-transparent'
                }`
              }
              style={({ isActive }) => ({
                color: isActive ? 'var(--neon-blue)' : 'hsl(var(--muted-foreground))',
                backgroundColor: isActive ? 'rgba(0, 212, 255, 0.05)' : undefined,
              })}
            >
              <item.icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        {/* Collapse Toggle */}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="flex items-center justify-center h-10 border-t border-border/50 transition-colors hover:bg-muted/50"
          style={{ color: 'hsl(var(--muted-foreground))' }}
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <header
          className="h-14 flex items-center justify-between px-6 border-b border-border/50 shrink-0"
          style={{ backgroundColor: 'rgba(17, 24, 39, 0.4)', backdropFilter: 'blur(12px)' }}
        >
          <h1 className="text-base font-semibold" style={{ color: 'hsl(var(--foreground))' }}>
            {pageTitle}
          </h1>
          <div className="flex items-center gap-3">
            <span className="text-xs px-2 py-1 rounded-full border"
              style={{
                color: 'var(--neon-green)', borderColor: 'rgba(0, 255, 65, 0.3)',
                backgroundColor: 'rgba(0, 255, 65, 0.05)'
              }}>
              SYSTEM ONLINE
            </span>
          </div>
        </header>

        {/* Page Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {children}
        </div>
      </main>
    </div>
  )
}
