import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { createContext, useContext, useState, type ReactNode } from 'react'
import ConversationPage from './pages/ConversationPage'
import PrayerPage from './pages/PrayerPage'
import AdminPage from './pages/AdminPage'
import DiaryListPage from './pages/DiaryListPage'
import DiaryEntryPage from './pages/DiaryEntryPage'
import PersonaGraphPage from './pages/PersonaGraphPage'

interface SessionContextType {
  isSessionActive: boolean
  setIsSessionActive: (active: boolean) => void
  activeSessionId: string | null
  setActiveSessionId: (id: string | null) => void
}

export const SessionContext = createContext<SessionContextType>({
  isSessionActive: false,
  setIsSessionActive: () => {},
  activeSessionId: null,
  setActiveSessionId: () => {},
})

export const useSession = () => useContext(SessionContext)

function AdminGuard({ children }: { children: ReactNode }) {
  const { isSessionActive } = useSession()
  if (isSessionActive) return <Navigate to="/" replace />
  return <>{children}</>
}

export default function App() {
  const [isSessionActive, setIsSessionActive] = useState(false)
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null)

  return (
    <SessionContext.Provider value={{ isSessionActive, setIsSessionActive, activeSessionId, setActiveSessionId }}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<ConversationPage />} />
          <Route path="/prayer" element={<PrayerPage />} />
          <Route path="/admin" element={<AdminGuard><AdminPage /></AdminGuard>} />
          <Route path="/admin/diary" element={<AdminGuard><DiaryListPage /></AdminGuard>} />
          <Route path="/admin/diary/:id" element={<AdminGuard><DiaryEntryPage /></AdminGuard>} />
          <Route path="/admin/persona" element={<AdminGuard><PersonaGraphPage /></AdminGuard>} />
        </Routes>
      </BrowserRouter>
    </SessionContext.Provider>
  )
}
