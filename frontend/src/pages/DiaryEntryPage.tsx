import NightSkyBackground from '../components/NightSkyBackground'

export default function DiaryEntryPage() {
  return (
    <NightSkyBackground>
      <div className="flex flex-col items-center min-h-screen text-white p-8">
        <h1 className="text-2xl font-bold mb-6">Diary Entry</h1>
        <p className="text-white/60">Loading entry...</p>
      </div>
    </NightSkyBackground>
  )
}
