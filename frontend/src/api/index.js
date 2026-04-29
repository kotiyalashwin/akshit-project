import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const http = axios.create({
  baseURL,
  withCredentials: false,
})

// --- Auth ---

export async function getAuthStatus() {
  const r = await http.get('/auth/status')
  return r.data
}

export function loginGoogleUrl() {
  return `${baseURL}/auth/google/login`
}

export async function logoutGoogle() {
  await http.post('/auth/logout')
}

// --- Resumes ---

export async function listResumes() {
  const r = await http.get('/resumes')
  return r.data
}

export async function uploadResume(file) {
  const fd = new FormData()
  fd.append('file', file)
  const r = await http.post('/resumes', fd)
  return r.data
}

export async function deleteResume(id) {
  await http.delete(`/resumes/${id}`)
}

// --- Jobs ---

export async function listJobs() {
  const r = await http.get('/jobs')
  return r.data
}

export async function getJob(id) {
  const r = await http.get(`/jobs/${id}`)
  return r.data
}

export async function createJob({ excelFile, baseResumeId }) {
  const fd = new FormData()
  fd.append('excel_file', excelFile)
  fd.append('base_resume_id', String(baseResumeId))
  const r = await http.post('/jobs', fd)
  return r.data
}

export async function getEmail(jobId, rowId) {
  const r = await http.get(`/jobs/${jobId}/rows/${rowId}/email`)
  return r.data
}

export function resumeDownloadUrl(jobId, rowId, format = 'md') {
  return `${baseURL}/jobs/${jobId}/rows/${rowId}/resume?format=${format}`
}
