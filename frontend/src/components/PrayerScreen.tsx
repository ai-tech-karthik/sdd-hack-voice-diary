import NightSkyBackground from './NightSkyBackground'

export default function PrayerScreen() {
  return (
    <NightSkyBackground>
      <div className="flex flex-col items-center justify-center min-h-screen text-white">
        <h1 className="text-4xl font-serif">Prayer Time</h1>
        <p className="text-white/60 mt-4 text-sm">PrayerScreen — implemented in step 8</p>
      </div>
    </NightSkyBackground>
  )
}
