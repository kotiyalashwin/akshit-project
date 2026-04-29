import { useEffect, useState } from 'react'

import { getAuthStatus } from '../api'

export function useAuthStatus() {
  const [status, setStatus] = useState({ connected: false, email: null })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  async function refresh() {
    setLoading(true)
    try {
      const data = await getAuthStatus()
      setStatus(data)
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

  return { ...status, loading, error, refresh }
}
