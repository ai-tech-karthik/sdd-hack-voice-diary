import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import NightSkyBackground from '../components/NightSkyBackground'
import PinGate from '../components/PinGate'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface EntryDetail {
  id: string
  date: string
  timestamp: string
  content: string | null
  is_fallback: boolean
}

export default function DiaryEntryPage() {
  const { id } = useParams<{ id: string }>()
  const [entry, setEntry] = useState<EntryDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)

  useEffect(() => {
    if (!id) return
    fetch(`${API_BASE}/diary/entries/${id}`)
      .then(r => {
        if (!r.ok) throw new Error('Not found')
        return r.json() as Promise<EntryDetail>
      })
      .then(data => {
        setEntry(data)
        setLoading(false)
      })
      .catch(() => {
        setError(true)
        setLoading(false)
      })
  }, [id])

  return (
    <NightSkyBackground>
      <PinGate>
        <div className="flex flex-col items-center min-h-screen text-white p-6 pt-12">
          <div className="w-full max-w-lg">
            <div className="flex items-center justify-between mb-6">
              <Link to="/admin/diary" className="text-white/50 text-sm hover:text-white/80 transition">← Diary</Link>
              {entry && (
                <div className="text-right">
                  <p className="text-white/80 text-sm">{entry.date}</p>
                  <p className="text-white/40 text-xs">{entry.timestamp}</p>
                </div>
              )}
            </div>

            {loading ? (
              <div className="flex justify-center py-12">
                <div className="w-6 h-6 border-2 border-white/40 border-t-white rounded-full animate-spin" />
              </div>
            ) : error ? (
              <p className="text-red-400 text-center py-12">Entry not found.</p>
            ) : entry ? (
              <div>
                {entry.is_fallback && (
                  <p className="text-amber-400/70 text-xs mb-4 text-center">
                    Note: This entry was saved as a raw transcript (synthesis unavailable)
                  </p>
                )}
                <div className="bg-white/5 rounded-xl p-6">
                  <p className="text-white/85 leading-relaxed whitespace-pre-wrap text-sm">
                    {entry.content || 'No content available.'}
                  </p>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      </PinGate>
    </NightSkyBackground>
  )
}
