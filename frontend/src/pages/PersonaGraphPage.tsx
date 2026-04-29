import { Link } from 'react-router-dom'
import NightSkyBackground from '../components/NightSkyBackground'
import PinGate from '../components/PinGate'
import PersonaGraph from '../components/PersonaGraph'

export default function PersonaGraphPage() {
  return (
    <NightSkyBackground>
      <PinGate>
        <div className="flex flex-col items-center min-h-screen text-white p-6 pt-12">
          <div className="w-full max-w-2xl">
            <div className="flex items-center justify-between mb-6">
              <h1 className="text-2xl font-bold">Persona Graph</h1>
              <Link to="/admin" className="text-white/50 text-sm hover:text-white/80 transition">← Admin</Link>
            </div>
            <PersonaGraph />
          </div>
        </div>
      </PinGate>
    </NightSkyBackground>
  )
}
