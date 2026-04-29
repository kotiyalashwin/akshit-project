import { Link } from 'react-router-dom'

import StatusPill from '../../components/StatusPill'
import { useJobsList } from '../../hooks/useJobsList'

function fmt(ts) {
  if (!ts) return ''
  return new Date(ts).toLocaleString()
}

export default function JobsList() {
  const { jobs, loading, error } = useJobsList()

  return (
    <div className="space-y-4">
      <h1 className="text-3xl font-semibold text-slate-900">Jobs</h1>

      {loading ? (
        <p className="text-slate-500">Loading…</p>
      ) : error ? (
        <p className="text-rose-600 text-sm">{error.message}</p>
      ) : jobs.length === 0 ? (
        <p className="text-slate-500">No jobs yet.</p>
      ) : (
        <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-slate-100 text-slate-600 text-left">
              <tr>
                <th className="px-4 py-2 font-medium">ID</th>
                <th className="px-4 py-2 font-medium">Status</th>
                <th className="px-4 py-2 font-medium">Rows</th>
                <th className="px-4 py-2 font-medium">Created</th>
                <th className="px-4 py-2 font-medium" />
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {jobs.map((j) => (
                <tr key={j.id}>
                  <td className="px-4 py-2 text-slate-900">#{j.id}</td>
                  <td className="px-4 py-2">
                    <StatusPill status={j.status} />
                  </td>
                  <td className="px-4 py-2 text-slate-700">
                    {j.row_counts?.done ?? 0}/{j.row_count} done
                    {(j.row_counts?.failed ?? 0) > 0 && (
                      <span className="ml-1 text-rose-600">
                        ({j.row_counts.failed} failed)
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-2 text-slate-500">{fmt(j.created_at)}</td>
                  <td className="px-4 py-2 text-right">
                    <Link to={`/jobs/${j.id}`} className="text-emerald-700 hover:underline">
                      Open
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
