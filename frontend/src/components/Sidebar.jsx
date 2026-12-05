
import './Sidebar.css'

import {
  LayoutDashboard,
  Pill,
  Package,
  Warehouse,
  Bell,
  FileText,
  Activity,
  Settings,
  LogOut,
} from 'lucide-react'

function Sidebar({ activePage, onNavigate, onLogout }) {
  const menuItems = [
    {
      name: 'Dashboard',
      icon: LayoutDashboard,
    },
    {
      name: 'Medicines',
      icon: Pill,
    },
    {
      name: 'Batches',
      icon: Package,
    },
    {
      name: 'Stock Management',
      icon: Warehouse,
    },
    {
      name: 'Alerts',
      icon: Bell,
    },
    {
      name: 'Reports',
      icon: FileText,
    },
  ]

  return (
    <aside className="sidebar">

      {/* Application branding */}
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Activity size={25} />
        </div>

        <div>
          <h2>HEALTH CONNECT</h2>
          <span>PUBLIC HEALTH ERP</span>
        </div>
      </div>

      {/* Main navigation */}
      <div className="sidebar-section">
        <p className="sidebar-label">MAIN MENU</p>

        <nav>
          {menuItems.map((item) => {
            const Icon = item.icon

            return (
              <button
                key={item.name}
                type="button"
                className={`sidebar-link ${
                  activePage === item.name ? 'active' : ''
                }`}
                onClick={() => onNavigate(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            )
          })}
        </nav>
      </div>

      {/* Bottom navigation */}
      <div className="sidebar-bottom">

        <button
          type="button"
          className={`sidebar-link ${
            activePage === 'Settings' ? 'active' : ''
          }`}
          onClick={() => onNavigate('Settings')}
        >
          <Settings size={19} />
          <span>Settings</span>
        </button>

        <button
          type="button"
          className="sidebar-link logout-link"
          onClick={onLogout}
        >
          <LogOut size={19} />
          <span>Logout</span>
        </button>

      </div>

    </aside>
  )
}

export default Sidebar
