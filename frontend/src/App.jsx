
import { useState } from 'react'
import Sidebar from './components/Sidebar'
import Settings from './pages/Settings'
import './App.css'

function App() {
  const [activePage, setActivePage] = useState('Dashboard')

  // Temporary logout handler until authentication is implemented
  const handleLogout = () => {
    alert('Authentication has not been implemented yet.')
  }

  return (
    <div className="app-container">

      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        onLogout={handleLogout}
      />

      <main className="main-content">

        {/* Application header */}
        <header className="main-header">
          <div>
            <h1>{activePage}</h1>
            <p>Welcome to HEALTH CONNECT ERP System</p>
          </div>

          <div className="header-user">
            <div className="user-avatar">AD</div>

            <div>
              <strong>Administrator</strong>
              <span>System Admin</span>
            </div>
          </div>
        </header>

        {/* Main page content */}
        <section className="page-content">

          {activePage === 'Settings' ? (
            <Settings />
          ) : (
            <>
              <h2>{activePage}</h2>

              <p>
                Your {activePage.toLowerCase()} workspace
                will appear here.
              </p>
            </>
          )}

        </section>

      </main>

    </div>
  )
}

export default App
