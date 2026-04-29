import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import RowDrawer from '../../components/RowDrawer'
import StatusPill from '../../components/StatusPill'
import { useJob } from '../../hooks/useJob'

export default function JobDetail() {
  const { id } = useParams()
  const jobId = Number(id)
  const { job, loading, error } = useJob(jobId)
  const [openRowId, setOpenRowId] = useState(null)

  if (loading) return <p className="text-slate-500">Loading…</p>
  if (error)
    return (
      <p className="text-rose-600 text-sm">
        {error.response?.data?.detail || error.message}
      </p>
    )
  if (!job) return null

  const counts = job.row_counts ?? {}
  const total = job.row_count ?? job.rows.length
  const done = counts.done ?? 0
  const failed = counts.failed ?? 0
  const pct = total > 0 ? Math.round(((done + failed) / total) * 100) : 0
  const openRow = job.rows.find((r) => r.id === openRowId)

  return (
    <div className="space-y-5">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-semibold text-slate-900">Job #{job.id}</h1>
          <div className="flex items-center gap-2 mt-1 text-sm text-slate-500">
            <StatusPill status={job.status} />
            <span>•</span>
            <span>{total} rows</span>
          </div>
        </div>
        <Link to="/jobs" className="text-sm text-slate-600 hover:underline">
          ← All jobs
        </Link>
      </header>

      <section className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="flex items-center justify-between text-sm mb-2">
          <span>
            Progress: {done + failed}/{total}
            {failed > 0 && (
              <span className="ml-2 text-rose-600">({failed} failed)</span>
            )}
          </span>
          <span className="text-slate-500">{pct}%</span>
        </div>
        <div className="h-2 bg-slate-100 rounded">
          <div
            className="h-full bg-emerald-500 rounded transition-all"
            style={{ width: `${pct}%` }}
          />
        </div>
      </section>

      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-slate-600 text-left">
            <tr>
              <th className="px-4 py-2 font-medium">Company</th>
              <th className="px-4 py-2 font-medium">Status</th>
              <th className="px-4 py-2 font-medium">Email</th>
              <th className="px-4 py-2 font-medium" />
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {job.rows.map((row) => (
              <tr key={row.id}>
                <td className="px-4 py-2 text-slate-900">{row.company_name}</td>
                <td className="px-4 py-2">
                  <StatusPill status={row.status} />
                  {row.error && (
                    <div className="mt-1 text-xs text-rose-600">{row.error}</div>
                  )}
                </td>
                <td className="px-4 py-2 text-slate-700">
                  {row.email_subject || '—'}
                </td>
                <td className="px-4 py-2 text-right">
                  <button
                    type="button"
                    disabled={row.status !== 'done' && row.status !== 'failed'}
                    onClick={() => setOpenRowId(row.id)}
                    className="text-emerald-700 hover:underline disabled:text-slate-400 disabled:no-underline"
                  >
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {openRow && (
        <RowDrawer jobId={job.id} row={openRow} onClose={() => setOpenRowId(null)} />
      )}
    </div>
  )
}
