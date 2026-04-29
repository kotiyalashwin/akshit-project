import { Link } from 'react-router-dom'

import { loginGoogleUrl } from '../../api'
import { useAuthStatus } from '../../hooks/useAuthStatus'
import { useJobsList } from '../../hooks/useJobsList'

export default function Dashboard() {
  const auth = useAuthStatus()
  const { jobs, loading } = useJobsList()
  const recent = jobs.slice(0, 5)

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-semibold text-slate-900">Jobify</h1>

      <section className="bg-white rounded-lg border border-slate-200 p-5">
        {auth.loading ? (
          <p className="text-slate-500">Checking Google connection…</p>
        ) : auth.connected ? (
          <p className="text-slate-700">
            Connected as <strong>{auth.email}</strong>.
          </p>
        ) : (
          <div className="flex items-center justify-between">
            <p className="text-slate-700">Connect a Google account to enable runs.</p>
            <a
              href={loginGoogleUrl()}
              className="px-4 py-2 rounded bg-slate-900 text-white text-sm font-medium hover:bg-slate-700"
            >
              Connect Google
            </a>
          </div>
        )}
      </section>

      <section className="bg-white rounded-lg border border-slate-200 p-5">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold text-slate-900">Recent jobs</h2>
          <Link
            to="/new"
            className="px-4 py-2 rounded bg-emerald-600 text-white text-sm font-medium hover:bg-emerald-700"
          >
            Start new run
          </Link>
        </div>
        {loading ? (
          <p className="text-slate-500">Loading…</p>
        ) : recent.length === 0 ? (
          <p className="text-slate-500">No jobs yet.</p>
        ) : (
          <ul className="divide-y divide-slate-100">
            {recent.map((j) => (
              <li key={j.id} className="py-2 flex items-center justify-between text-sm">
                <Link to={`/jobs/${j.id}`} className="text-slate-900 hover:underline">
                  Job #{j.id}
                </Link>
                <span className="text-slate-500">
                  {j.row_count} rows • {j.status}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
