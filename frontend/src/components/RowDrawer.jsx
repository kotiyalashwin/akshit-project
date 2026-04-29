import { useEffect, useState } from 'react'

import { getEmail, resumeDownloadUrl } from '../api'
import MarkdownPreview from './MarkdownPreview'
import StatusPill from './StatusPill'

export default function RowDrawer({ jobId, row, onClose }) {
  const [email, setEmail] = useState(null)
  const [resumeMd, setResumeMd] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!row || row.status !== 'done') return
    let cancelled = false

    getEmail(jobId, row.id)
      .then((data) => {
        if (!cancelled) setEmail(data)
      })
      .catch((e) => {
        if (!cancelled) setError(e)
      })

    fetch(resumeDownloadUrl(jobId, row.id, 'md'))
      .then((r) => r.text())
      .then((text) => {
        if (!cancelled) setResumeMd(text)
      })
      .catch((e) => {
        if (!cancelled) setError(e)
      })

    return () => {
      cancelled = true
    }
  }, [jobId, row?.id, row?.status])

  if (!row) return null

  return (
    <div className="fixed inset-0 z-30 flex">
      <div
        className="flex-1 bg-slate-900/30"
        onClick={onClose}
        role="presentation"
      />
      <aside className="w-full max-w-2xl bg-white border-l border-slate-200 overflow-y-auto">
        <div className="p-6 space-y-6">
          <header className="flex items-start justify-between">
            <div>
              <h2 className="text-xl font-semibold text-slate-900">{row.company_name}</h2>
              <div className="flex items-center gap-2 text-sm text-slate-500 mt-1">
                <StatusPill status={row.status} />
                {row.error && (
                  <span className="text-rose-600">— {row.error}</span>
                )}
              </div>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="text-slate-400 hover:text-slate-600"
              aria-label="Close"
            >
              ✕
            </button>
          </header>

          {row.status !== 'done' && (
            <p className="text-slate-500 text-sm">
              {row.status === 'failed'
                ? 'Row failed; no outputs to show.'
                : 'Row is still processing…'}
            </p>
          )}

          {row.status === 'done' && (
            <>
              <section className="space-y-3">
                <h3 className="font-semibold text-slate-900">Email draft</h3>
                {error && <p className="text-rose-600 text-sm">{error.message}</p>}
                {email ? (
                  <div className="bg-slate-50 border border-slate-200 rounded p-4 space-y-2 text-sm">
                    <div>
                      <span className="text-slate-500">Subject:</span>{' '}
                      <span className="text-slate-900">{email.subject}</span>
                    </div>
                    <pre className="whitespace-pre-wrap font-sans text-slate-800">
                      {email.body}
                    </pre>
                    {email.gmail_draft_url && (
                      <a
                        href={email.gmail_draft_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-block mt-2 text-emerald-700 hover:underline"
                      >
                        Open in Gmail →
                      </a>
                    )}
                  </div>
                ) : (
                  <p className="text-slate-500 text-sm">Loading…</p>
                )}
              </section>

              <section className="space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="font-semibold text-slate-900">Tailored resume</h3>
                  <div className="flex gap-2 text-sm">
                    <a
                      href={resumeDownloadUrl(jobId, row.id, 'md')}
                      className="px-3 py-1 rounded border border-slate-300 hover:bg-slate-100"
                    >
                      MD
                    </a>
                    <a
                      href={resumeDownloadUrl(jobId, row.id, 'pdf')}
                      className="px-3 py-1 rounded border border-slate-300 hover:bg-slate-100"
                    >
                      PDF
                    </a>
                    <a
                      href={resumeDownloadUrl(jobId, row.id, 'docx')}
                      className="px-3 py-1 rounded border border-slate-300 hover:bg-slate-100"
                    >
                      DOCX
                    </a>
                  </div>
                </div>
                <div className="bg-white border border-slate-200 rounded p-4 max-h-[60vh] overflow-y-auto">
                  <MarkdownPreview source={resumeMd} />
                </div>
              </section>
            </>
          )}
        </div>
      </aside>
    </div>
  )
}
