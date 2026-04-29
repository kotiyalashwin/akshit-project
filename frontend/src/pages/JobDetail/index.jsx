import { useParams } from 'react-router-dom'

export default function JobDetail() {
  const { id } = useParams()
  return <h1 className="text-2xl font-semibold">Job {id}</h1>
}
