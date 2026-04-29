import { useEffect, useState } from 'react'

import { deleteResume, listResumes, uploadResume } from '../api'

export default function ResumeManager() {
  const [resumes, setResumes] = useState([])
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)

  async function refresh() {
    try {
      setResumes(await listResumes())
    } catch (e) {
      setError(e)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  async function onFile(e) {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    setError(null)
    try {
      await uploadResume(file)
      await refresh()
    } catch (err) {
      setError(err)
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  async function onDelete(id) {
    if (!confirm('Delete this resume?')) return
    try {
      await deleteResume(id)
      await refresh()
    } catch (err) {
      setError(err)
    }
  }

  const mostRecentId = resumes.length > 0 ? resumes[0].id : null

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-lg font-semibold text-slate-900">Base resumes</h2>
        <label className="px-4 py-2 rounded bg-slate-900 text-white text-sm font-medium cursor-pointer hover:bg-slate-700">
          {uploading ? 'Uploading…' : 'Upload PDF / DOCX'}
          <input
            type="file"
            accept=".pdf,.docx"
            onChange={onFile}
            className="hidden"
            disabled={uploading}
          />
        </label>
      </div>

      {error && (
        <p className="mb-3 text-sm text-rose-600">
          {error.response?.data?.detail || error.message}
        </p>
      )}

      {resumes.length === 0 ? (
        <p className="text-slate-500">No resumes yet.</p>
      ) : (
        <ul className="divide-y divide-slate-100">
          {resumes.map((r) => (
            <li key={r.id} className="py-3 flex items-center justify-between text-sm">
              <div>
                <span className="text-slate-900">{r.filename}</span>
                {r.id === mostRecentId && (
                  <span className="ml-2 px-2 py-0.5 text-xs rounded bg-emerald-100 text-emerald-700">
                    Default (most recent)
                  </span>
                )}
              </div>
              <button
                type="button"
                onClick={() => onDelete(r.id)}
                className="text-rose-600 hover:underline"
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
