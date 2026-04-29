import { useEffect, useRef, useState } from 'react'

import { getJob } from '../api'

const TERMINAL_STATES = new Set(['done', 'failed'])
const POLL_INTERVAL_MS = 2000

export function useJob(id) {
  const [job, setJob] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const intervalRef = useRef(null)

  useEffect(() => {
    let cancelled = false

    async function tick() {
      try {
        const data = await getJob(id)
        if (cancelled) return
        setJob(data)
        setError(null)
        if (TERMINAL_STATES.has(data.status) && intervalRef.current) {
          clearInterval(intervalRef.current)
          intervalRef.current = null
        }
      } catch (e) {
        if (!cancelled) setError(e)
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    tick()
    intervalRef.current = setInterval(tick, POLL_INTERVAL_MS)
    return () => {
      cancelled = true
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
        intervalRef.current = null
      }
    }
  }, [id])

  return { job, loading, error }
}
