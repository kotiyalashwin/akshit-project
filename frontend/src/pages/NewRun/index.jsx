import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { createJob, listResumes } from '../../api'

const STEPS = ['Pick resume', 'Upload Excel', 'Confirm']

export default function NewRun() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [resumes, setResumes] = useState([])
  const [resumeId, setResumeId] = useState(null)
  const [excelFile, setExcelFile] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    listResumes()
      .then((rs) => {
        setResumes(rs)
        if (rs.length > 0 && resumeId === null) setResumeId(rs[0].id)
      })
      .catch((e) => setError(e))
  }, [])

  async function onSubmit() {
    if (!resumeId || !excelFile) return
    setSubmitting(true)
    setError(null)
    try {
      const { job_id } = await createJob({ excelFile, baseResumeId: resumeId })
      navigate(`/jobs/${job_id}`)
    } catch (e) {
      setError(e)
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-semibold text-slate-900">New run</h1>

      <ol className="flex items-center gap-4 text-sm">
        {STEPS.map((label, i) => (
          <li
            key={label}
            className={`flex items-center gap-2 ${
              i === step ? 'text-slate-900 font-semibold' : 'text-slate-500'
            }`}
          >
            <span
              className={`w-6 h-6 rounded-full flex items-center justify-center text-xs ${
                i <= step ? 'bg-slate-900 text-white' : 'bg-slate-200 text-slate-500'
              }`}
            >
              {i + 1}
            </span>
            {label}
          </li>
        ))}
      </ol>

      <section className="bg-white rounded-lg border border-slate-200 p-5">
        {step === 0 && (
          <PickResume
            resumes={resumes}
            value={resumeId}
            onChange={setResumeId}
            onNext={() => setStep(1)}
          />
        )}
        {step === 1 && (
          <PickExcel
            file={excelFile}
            onChange={setExcelFile}
            onBack={() => setStep(0)}
            onNext={() => setStep(2)}
          />
        )}
        {step === 2 && (
          <Confirm
            resume={resumes.find((r) => r.id === resumeId)}
            file={excelFile}
            onBack={() => setStep(1)}
            onSubmit={onSubmit}
            submitting={submitting}
            error={error}
          />
        )}
      </section>
    </div>
  )
}

function PickResume({ resumes, value, onChange, onNext }) {
  if (resumes.length === 0) {
    return (
      <p className="text-slate-500">
        No base resumes uploaded yet. Add one in <strong>Settings</strong> first.
      </p>
    )
  }
  return (
    <div className="space-y-4">
      <p className="text-slate-700">Pick the base resume to tailor.</p>
      <ul className="space-y-2">
        {resumes.map((r) => (
          <li key={r.id}>
            <label className="flex items-center gap-3 p-3 rounded border border-slate-200 hover:bg-slate-50 cursor-pointer">
              <input
                type="radio"
                name="resume"
                checked={value === r.id}
                onChange={() => onChange(r.id)}
              />
              <span className="text-sm text-slate-900">{r.filename}</span>
            </label>
          </li>
        ))}
      </ul>
      <button
        type="button"
        onClick={onNext}
        disabled={value === null}
        className="px-4 py-2 rounded bg-slate-900 text-white text-sm disabled:opacity-50"
      >
        Next
      </button>
    </div>
  )
}

function PickExcel({ file, onChange, onBack, onNext }) {
  return (
    <div className="space-y-4">
      <p className="text-slate-700">
        Upload your <code>companies.xlsx</code>. Must have headers <code>Name</code>,{' '}
        <code>JD</code>, optional <code>Mails</code>.
      </p>
      <input
        type="file"
        accept=".xlsx"
        onChange={(e) => onChange(e.target.files?.[0] ?? null)}
        className="block"
      />
      {file && (
        <p className="text-sm text-slate-500">
          Selected: <strong>{file.name}</strong> ({Math.round(file.size / 1024)} KB)
        </p>
      )}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={onBack}
          className="px-4 py-2 rounded border border-slate-300 text-sm"
        >
          Back
        </button>
        <button
          type="button"
          onClick={onNext}
          disabled={!file}
          className="px-4 py-2 rounded bg-slate-900 text-white text-sm disabled:opacity-50"
        >
          Next
        </button>
      </div>
    </div>
  )
}

function Confirm({ resume, file, onBack, onSubmit, submitting, error }) {
  return (
    <div className="space-y-4">
      <p className="text-slate-700">Ready to start?</p>
      <dl className="grid grid-cols-[max-content,1fr] gap-x-4 gap-y-2 text-sm">
        <dt className="text-slate-500">Base resume:</dt>
        <dd className="text-slate-900">{resume?.filename}</dd>
        <dt className="text-slate-500">Excel:</dt>
        <dd className="text-slate-900">{file?.name}</dd>
      </dl>
      {error && (
        <p className="text-sm text-rose-600">
          {error.response?.data?.detail || error.message}
        </p>
      )}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={onBack}
          disabled={submitting}
          className="px-4 py-2 rounded border border-slate-300 text-sm"
        >
          Back
        </button>
        <button
          type="button"
          onClick={onSubmit}
          disabled={submitting}
          className="px-4 py-2 rounded bg-emerald-600 text-white text-sm disabled:opacity-50"
        >
          {submitting ? 'Submitting…' : 'Start run'}
        </button>
      </div>
    </div>
  )
}
