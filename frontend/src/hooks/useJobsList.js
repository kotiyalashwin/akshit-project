import { useEffect, useState } from 'react'

import { listJobs } from '../api'

export function useJobsList() {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  async function refresh() {
    setLoading(true)
    try {
      const data = await listJobs()
      setJobs(data)
      setError(null)
    } catch (e) {
      setError(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  return { jobs, loading, error, refresh }
}
