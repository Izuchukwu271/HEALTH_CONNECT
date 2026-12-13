
import { useState } from 'react'
import {
  Building2,
  UserRound,
  Bell,
  ShieldCheck,
  Save,
} from 'lucide-react'
import './Settings.css'

function Settings() {
  const [notifications, setNotifications] = useState({
    lowStock: true,
    expiryAlerts: true,
    systemUpdates: false,
  })

  const [facilityName, setFacilityName] = useState(
    'Central Health Facility'
  )

  const [saved, setSaved] = useState(false)

  const updateNotification = (name) => {
    setNotifications((previous) => ({
      ...previous,
      [name]: !previous[name],
    }))

    setSaved(false)
  }

  const handleSave = (event) => {
    event.preventDefault()

    // Temporary local confirmation.
    // Permanent database saving will be implemented later.
    setSaved(true)
  }

  return (
    <div className="settings-page">

      <div className="settings-intro">
        <div>
          <h2>System Settings</h2>
          <p>
            Manage your facility configuration and
            application preferences.
          </p>
        </div>
      </div>

      <form onSubmit={handleSave}>

        {/* Facility configuration */}
        <section className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <Building2 size={20} />
            </div>

            <div>
              <h3>Facility Configuration</h3>
              <p>Manage your healthcare facility information.</p>
            </div>
          </div>

          <div className="settings-field">
            <label htmlFor="facilityName">Facility Name</label>

            <input
              id="facilityName"
              type="text"
              value={facilityName}
              onChange={(event) => {
                setFacilityName(event.target.value)
                setSaved(false)
              }}
              required
            />
          </div>
        </section>

        {/* Administrator profile */}
        <section className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <UserRound size={20} />
            </div>

            <div>
              <h3>Administrator Profile</h3>
              <p>Currently signed-in account information.</p>
            </div>
          </div>

          <div className="profile-details">
            <div>
              <span>Account Name</span>
              <strong>Administrator</strong>
            </div>

            <div>
              <span>Role</span>
              <strong>System Administrator</strong>
            </div>

            <div>
              <span>Access Level</span>
              <strong>Administrative</strong>
            </div>
          </div>
        </section>

        {/* Notifications */}
        <section className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <Bell size={20} />
            </div>

            <div>
              <h3>Notification Preferences</h3>
              <p>Choose which system notifications to enable.</p>
            </div>
          </div>

          <div className="notification-options">

            <label className="notification-option">
              <div>
                <strong>Low Stock Alerts</strong>
                <span>Receive notifications when stock is low.</span>
              </div>

              <input
                type="checkbox"
                checked={notifications.lowStock}
                onChange={() => updateNotification('lowStock')}
              />
            </label>

            <label className="notification-option">
              <div>
                <strong>Expiry Alerts</strong>
                <span>Receive alerts for medicines nearing expiry.</span>
              </div>

              <input
                type="checkbox"
                checked={notifications.expiryAlerts}
                onChange={() => updateNotification('expiryAlerts')}
              />
            </label>

            <label className="notification-option">
              <div>
                <strong>System Updates</strong>
                <span>Receive application update notifications.</span>
              </div>

              <input
                type="checkbox"
                checked={notifications.systemUpdates}
                onChange={() => updateNotification('systemUpdates')}
              />
            </label>

          </div>
        </section>

        {/* Security information */}
        <section className="settings-card">
          <div className="settings-card-heading">
            <div className="settings-icon">
              <ShieldCheck size={20} />
            </div>

            <div>
              <h3>Security</h3>
              <p>Application security configuration.</p>
            </div>
          </div>

          <div className="security-status">
            <span>Authentication system</span>
            <span className="status-pending">Implementation pending</span>
          </div>
        </section>

        <div className="settings-actions">
          {saved && (
            <span className="save-success">
              Preferences updated locally.
            </span>
          )}

          <button type="submit" className="save-settings">
            <Save size={17} />
            Save Preferences
          </button>
        </div>

      </form>
    </div>
  )
}

export default Settings
