import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import NightSkyBackground from '../components/NightSkyBackground'
import PinGate from '../components/PinGate'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface DiaryEntry {
  id: string
  sequence_number: number
  date: string
  timestamp: string
}

export default function DiaryListPage() {
  const [entries, setEntries] = useState<DiaryEntry[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch(`${API_BASE}/diary/entries`)
      .then(r => r.json())
      .then((data: DiaryEntry[]) => {
        setEntries(data)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  return (
    <NightSkyBackground>
      <PinGate>
        <div className="flex flex-col items-center min-h-screen text-white p-6 pt-12">
          <div className="w-full max-w-lg">
            <div className="flex items-center justify-between mb-6">
              <h1 className="text-2xl font-bold">Diary Entries</h1>
              <Link to="/admin" className="text-white/50 text-sm hover:text-white/80 transition">← Admin</Link>
            </div>

            {loading ? (
              <div className="flex justify-center py-12">
                <div className="w-6 h-6 border-2 border-white/40 border-t-white rounded-full animate-spin" />
              </div>
            ) : entries.length === 0 ? (
              <div className="text-center py-12 text-white/50">
                <p>No entries yet — your first diary entry will appear here after your first session.</p>
              </div>
            ) : (
              <div className="bg-white/5 rounded-xl overflow-hidden">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-white/10">
                      <th className="text-left py-3 px-4 text-white/50 text-xs font-medium uppercase tracking-wider">#</th>
                      <th className="text-left py-3 px-4 text-white/50 text-xs font-medium uppercase tracking-wider">Date</th>
                      <th className="text-left py-3 px-4 text-white/50 text-xs font-medium uppercase tracking-wider">Time</th>
                    </tr>
                  </thead>
                  <tbody>
                    {entries.map((entry, i) => (
                      <tr
                        key={entry.id}
                        className={`border-b border-white/5 last:border-0 ${i % 2 === 0 ? '' : 'bg-white/[0.02]'}`}
                      >
                        <td className="py-3 px-4 text-white/40 text-sm">{entry.sequence_number}</td>
                        <td className="py-3 px-4">
                          <Link to={`/admin/diary/${entry.id}`} className="text-white hover:text-amber-300 transition text-sm">
                            {entry.date}
                          </Link>
                        </td>
                        <td className="py-3 px-4 text-white/60 text-sm">{entry.timestamp}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </PinGate>
    </NightSkyBackground>
  )
}
