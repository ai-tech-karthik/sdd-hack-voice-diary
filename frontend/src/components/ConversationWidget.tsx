import { useState, useCallback, useRef } from 'react'
import { useConversation } from '@11labs/react'
import { useNavigate } from 'react-router-dom'
import { useSession } from '../App'
import { getSessionContext, startSession, completeSession, type SessionContext } from '../lib/api'

type WidgetState = 'idle' | 'connecting' | 'active' | 'error'

interface TranscriptMessage {
  role: 'user' | 'ai'
  message: string
}

export default function ConversationWidget() {
  const [state, setState] = useState<WidgetState>('idle')
  const [errorMsg, setErrorMsg] = useState<string>('')
  const [transcript, setTranscript] = useState<TranscriptMessage[]>([])
  const sessionContextRef = useRef<SessionContext | null>(null)
  const sessionIdRef = useRef<string | null>(null)
  // Track state in a ref so closures inside useConversation see the latest value
  const stateRef = useRef<WidgetState>('idle')
  const transcriptRef = useRef<TranscriptMessage[]>([])
  const navigate = useNavigate()
  const { setIsSessionActive, setActiveSessionId } = useSession()

  const syncState = (s: WidgetState) => {
    stateRef.current = s
    setState(s)
  }

  const syncTranscript = (msgs: TranscriptMessage[]) => {
    transcriptRef.current = msgs
    setTranscript(msgs)
  }

  const handleCompleteSession = useCallback(async (transcriptData: TranscriptMessage[]) => {
    const sessionId = sessionIdRef.current
    if (!sessionId) return
    try {
      await completeSession(sessionId, transcriptData)
    } catch (e) {
      console.error('Failed to complete session:', e)
    } finally {
      setIsSessionActive(false)
      setActiveSessionId(null)
      sessionIdRef.current = null
    }
  }, [setIsSessionActive, setActiveSessionId])

  const conversation = useConversation({
    // onMessage receives { message: string; source: 'user' | 'ai' } in @11labs/react@0.0.5
    onMessage: ({ message, source }: { message: string; source: 'user' | 'ai' }) => {
      const next = [...transcriptRef.current, { role: source, message }]
      const trimmed = next.slice(-8) // keep last 8 messages (4 exchanges)
      syncTranscript(trimmed)
    },
    // onConnect receives { conversationId: string }
    onConnect: (_props: { conversationId: string }) => {
      console.log('ElevenLabs session connected:', _props.conversationId)
      syncState('active')
    },
    onDisconnect: () => {
      console.log('ElevenLabs session disconnected')
      if (stateRef.current === 'active') {
        syncState('idle')
      }
    },
    // onError receives (message: string, context?: any) in @11labs/client@0.0.5
    onError: (message: string, _context?: unknown) => {
      const msg = message || 'Connection issue with voice agent — please try again'
      setErrorMsg(msg)
      syncState('error')
      setIsSessionActive(false)
    },
    clientTools: {
      prayer_transition: async (_parameters: unknown) => {
        navigate('/prayer')
        return 'navigated to prayer screen'
      },
      session_end: async (_parameters: unknown) => {
        await handleCompleteSession(transcriptRef.current)
        return 'session ended'
      },
    },
  })

  const handleMicClick = useCallback(async () => {
    if (stateRef.current === 'connecting' || stateRef.current === 'active') return

    setErrorMsg('')
    syncState('connecting')
    syncTranscript([])

    // Step 1: Get session context
    let ctx: SessionContext
    try {
      ctx = await getSessionContext()
      sessionContextRef.current = ctx
    } catch {
      setErrorMsg('Could not connect to diary service — please try again')
      syncState('error')
      return
    }

    // Step 2: Start session (get signed URL)
    let sessionId: string
    let signedUrl: string
    try {
      const res = await startSession()
      sessionId = res.session_id
      signedUrl = res.signed_url
      sessionIdRef.current = sessionId
    } catch {
      setErrorMsg('Could not start session — please try again')
      syncState('error')
      return
    }

    setIsSessionActive(true)
    setActiveSessionId(sessionId)

    // Step 3: Open WebRTC session
    try {
      const dynamicVariables: Record<string, string | number | boolean> = {
        user_name: ctx.user_name || '',
        agent_name: ctx.agent_name || 'Aria',
        is_first_run: ctx.is_first_run,
        yesterday_followups: ctx.yesterday_followups || '',
        known_people: JSON.stringify(ctx.known_people || []),
        conversation_duration_min: ctx.conversation_duration_min || 15,
        prayer_duration_min: ctx.prayer_duration_min || 5,
        failed_job_notification: ctx.failed_job_notification || '',
      }

      await conversation.startSession({
        signedUrl,
        dynamicVariables,
      })
    } catch {
      setErrorMsg('Connection issue with voice agent — please try again')
      syncState('error')
      setIsSessionActive(false)
      setActiveSessionId(null)
    }
  }, [conversation, navigate, setIsSessionActive, setActiveSessionId, handleCompleteSession])

  const handleStopClick = useCallback(async () => {
    await conversation.endSession()
    await handleCompleteSession(transcriptRef.current)
    syncState('idle')
  }, [conversation, handleCompleteSession])

  return (
    <div className="flex flex-col items-center gap-6 px-4">
      {/* Mic button */}
      <button
        onClick={state === 'active' ? handleStopClick : handleMicClick}
        disabled={state === 'connecting' || state === 'error'}
        className={[
          'w-24 h-24 rounded-full flex items-center justify-center transition-all duration-300 border-2',
          state === 'idle' && 'bg-white/10 border-white/30 hover:bg-white/20 animate-pulse cursor-pointer',
          state === 'connecting' && 'bg-white/5 border-white/10 cursor-not-allowed',
          state === 'active' && 'bg-amber-500/30 border-amber-400 shadow-lg shadow-amber-500/30 cursor-pointer',
          state === 'error' && 'bg-red-500/10 border-red-500/30 cursor-not-allowed',
        ].filter(Boolean).join(' ')}
        aria-label={state === 'active' ? 'Stop session' : 'Start session'}
      >
        {state === 'connecting' ? (
          <div className="w-8 h-8 border-2 border-white/40 border-t-white rounded-full animate-spin" />
        ) : (
          <svg className="w-10 h-10 text-white" fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 1a4 4 0 0 1 4 4v6a4 4 0 0 1-8 0V5a4 4 0 0 1 4-4zm6 10a6 6 0 0 1-12 0H4a8 8 0 0 0 7 7.93V21H9v2h6v-2h-2v-2.07A8 8 0 0 0 20 11h-2z"/>
          </svg>
        )}
      </button>

      {/* Status text */}
      <div className="text-center">
        {state === 'idle' && <p className="text-white/50 text-sm">Tap to begin your diary session</p>}
        {state === 'connecting' && <p className="text-white/70 text-sm">Connecting...</p>}
        {state === 'active' && <p className="text-amber-300/80 text-sm">Session active — tap to end</p>}
        {state === 'error' && (
          <div>
            <p className="text-red-400 text-sm mb-2">{errorMsg || 'Connection error'}</p>
            <button
              onClick={() => syncState('idle')}
              className="text-white/60 text-xs underline"
            >
              Try again
            </button>
          </div>
        )}
      </div>

      {/* Live transcript */}
      {state === 'active' && transcript.length > 0 && (
        <div className="w-full max-w-sm bg-white/5 rounded-xl p-4 space-y-2 max-h-48 overflow-y-auto">
          {transcript.slice(-4).map((msg, i) => (
            <div key={i} className={`text-xs ${msg.role === 'user' ? 'text-white/80 text-right' : 'text-amber-200/80 text-left'}`}>
              <span className="opacity-50">{msg.role === 'user' ? 'You' : 'Aria'}: </span>
              {msg.message}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
