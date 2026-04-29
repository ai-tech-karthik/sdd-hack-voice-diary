import NightSkyBackground from '../components/NightSkyBackground'
import PersonaGraph from '../components/PersonaGraph'

export default function PersonaGraphPage() {
  return (
    <NightSkyBackground>
      <div className="flex flex-col items-center min-h-screen text-white p-8">
        <h1 className="text-2xl font-bold mb-6">Persona Graph</h1>
        <PersonaGraph />
      </div>
    </NightSkyBackground>
  )
}
