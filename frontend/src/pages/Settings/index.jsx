import { loginGoogleUrl, logoutGoogle } from '../../api'
import ResumeManager from '../../components/ResumeManager'
import { useAuthStatus } from '../../hooks/useAuthStatus'

export default function Settings() {
  const auth = useAuthStatus()

  async function onDisconnect() {
    if (!confirm('Disconnect Google?')) return
    await logoutGoogle()
    auth.refresh()
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-semibold text-slate-900">Settings</h1>

      <section className="bg-white rounded-lg border border-slate-200 p-5">
        <h2 className="text-lg font-semibold text-slate-900 mb-3">Google account</h2>
        {auth.loading ? (
          <p className="text-slate-500">Checking…</p>
        ) : auth.connected ? (
          <div className="flex items-center justify-between text-sm">
            <p className="text-slate-700">
              Connected as <strong>{auth.email}</strong>.
            </p>
            <button
              type="button"
              onClick={onDisconnect}
              className="px-3 py-1.5 rounded border border-slate-300 text-slate-700 hover:bg-slate-100"
            >
              Disconnect
            </button>
          </div>
        ) : (
          <a
            href={loginGoogleUrl()}
            className="inline-block px-4 py-2 rounded bg-slate-900 text-white text-sm font-medium hover:bg-slate-700"
          >
            Connect Google
          </a>
        )}
      </section>

      <section className="bg-white rounded-lg border border-slate-200 p-5">
        <ResumeManager />
      </section>
    </div>
  )
}
