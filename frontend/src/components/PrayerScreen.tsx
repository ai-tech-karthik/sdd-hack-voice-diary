import { useEffect, useState, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import NightSkyBackground from './NightSkyBackground'
import { useSession } from '../App'
import { completeSession } from '../lib/api'
import * as audio from '../lib/audio'

export default function PrayerScreen() {
  const { activeSessionId, setIsSessionActive, setActiveSessionId } = useSession()
  const navigate = useNavigate()
  const [secondsLeft, setSecondsLeft] = useState<number | null>(null)
  const [showGoodnight, setShowGoodnight] = useState(false)
  const sessionCompletedRef = useRef(false)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const handleSessionComplete = useCallback(async () => {
    if (sessionCompletedRef.current) return
    sessionCompletedRef.current = true

    audio.stop()
    setShowGoodnight(true)

    const sessionId = activeSessionId
    if (sessionId) {
      try {
        await completeSession(sessionId, [])
      } catch (e) {
        console.error('Failed to complete session from prayer screen:', e)
      }
    }

    setIsSessionActive(false)
    setActiveSessionId(null)
  }, [activeSessionId, setIsSessionActive, setActiveSessionId])

  useEffect(() => {
    // Start flute music immediately on mount
    audio.play('/flute.mp3')

    // Get duration and set countdown
    const initTimer = () => {
      const duration = audio.getDuration()
      setSecondsLeft(Math.floor(duration))

      timerRef.current = setInterval(() => {
        setSecondsLeft(prev => {
          if (prev === null || prev <= 1) {
            if (timerRef.current) clearInterval(timerRef.current)
            return 0
          }
          return prev - 1
        })
      }, 1000)
    }

    // Small delay to allow audio metadata to load
    const initDelay = setTimeout(initTimer, 500)

    // Handle natural end of music
    audio.onEnd(() => {
      handleSessionComplete()
    })

    return () => {
      clearTimeout(initDelay)
      if (timerRef.current) clearInterval(timerRef.current)
    }
  }, [handleSessionComplete])

  // When secondsLeft hits 0, complete the session
  useEffect(() => {
    if (secondsLeft === 0 && !sessionCompletedRef.current) {
      handleSessionComplete()
    }
  }, [secondsLeft, handleSessionComplete])

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60)
    const s = seconds % 60
    return `${m}:${s.toString().padStart(2, '0')}`
  }

  return (
    <NightSkyBackground>
      <div className="flex flex-col items-center justify-center min-h-screen text-white relative">
        {!showGoodnight ? (
          <>
            <h1
              className="text-5xl font-serif text-white/90 tracking-wide mb-8"
              style={{ fontFamily: 'Georgia, "Times New Roman", serif' }}
            >
              Prayer Time
            </h1>

            {secondsLeft !== null && secondsLeft > 0 && (
              <p className="text-white/40 text-sm tracking-widest">
                {formatTime(secondsLeft)} remaining
              </p>
            )}
          </>
        ) : (
          <div className="text-center animate-fade-in">
            <h1
              className="text-5xl font-serif text-white/90 tracking-wide"
              style={{ fontFamily: 'Georgia, "Times New Roman", serif' }}
            >
              Good night
            </h1>
            <p className="text-white/40 text-sm mt-4 tracking-widest">Rest well</p>
          </div>
        )}
      </div>
    </NightSkyBackground>
  )
}
