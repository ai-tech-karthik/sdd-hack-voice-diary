import { Link } from 'react-router-dom'
import PinGate from '../components/PinGate'
import NightSkyBackground from '../components/NightSkyBackground'

export default function AdminPage() {
  return (
    <NightSkyBackground>
      <PinGate>
        <div className="flex flex-col items-center justify-center min-h-screen text-white p-8">
          <h1 className="text-3xl font-bold mb-8">Admin</h1>
          <div className="flex flex-col gap-4 w-full max-w-xs">
            <Link to="/admin/diary" className="text-center py-3 px-6 bg-white/10 rounded-lg hover:bg-white/20 transition">
              Diary Entries
            </Link>
            <Link to="/admin/persona" className="text-center py-3 px-6 bg-white/10 rounded-lg hover:bg-white/20 transition">
              Persona Graph
            </Link>
          </div>
        </div>
      </PinGate>
    </NightSkyBackground>
  )
}
