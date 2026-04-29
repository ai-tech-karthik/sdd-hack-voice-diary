import NightSkyBackground from '../components/NightSkyBackground'
import ConversationWidget from '../components/ConversationWidget'

export default function ConversationPage() {
  return (
    <NightSkyBackground>
      <div className="flex flex-col items-center justify-center min-h-screen">
        <ConversationWidget />
      </div>
    </NightSkyBackground>
  )
}
