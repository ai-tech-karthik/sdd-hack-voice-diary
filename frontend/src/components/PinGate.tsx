import { useState, useEffect } from 'react'
import type { ReactNode } from 'react'

const SESSION_KEY = 'wise_diary_pin_auth'
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface Props {
  children: ReactNode
}

type PinMode = 'loading' | 'setup' | 'entry' | 'authenticated'

export default function PinGate({ children }: Props) {
  const [mode, setMode] = useState<PinMode>('loading')
  const [pin, setPin] = useState('')
  const [confirmPin, setConfirmPin] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    // Check if already authenticated this session
    if (sessionStorage.getItem(SESSION_KEY) === 'true') {
      setMode('authenticated')
      return
    }

    // Check if PIN is set
    fetch(`${API_BASE}/settings`)
      .then(r => r.json())
      .then((data: { pin_hash?: string | null }) => {
        setMode(data.pin_hash ? 'entry' : 'setup')
      })
      .catch(() => setMode('entry'))
  }, [])

  const handleSetPin = async () => {
    if (pin.length !== 4 || !/^\d{4}$/.test(pin)) {
      setError('PIN must be 4 digits')
      return
    }
    if (pin !== confirmPin) {
      setError('PINs do not match')
      return
    }
    try {
      const res = await fetch(`${API_BASE}/admin/set-pin`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pin }),
      })
      if (!res.ok) throw new Error('Failed')
      sessionStorage.setItem(SESSION_KEY, 'true')
      setMode('authenticated')
    } catch {
      setError('Failed to set PIN — please try again')
    }
  }

  const handleVerifyPin = async () => {
    if (pin.length !== 4) return
    try {
      const res = await fetch(`${API_BASE}/admin/verify-pin`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pin }),
      })
      const data: { success: boolean } = await res.json()
      if (data.success) {
        sessionStorage.setItem(SESSION_KEY, 'true')
        setMode('authenticated')
      } else {
        setError('Incorrect PIN — try again')
        setPin('')
      }
    } catch {
      setError('Could not verify PIN — please try again')
    }
  }

  if (mode === 'authenticated') return <>{children}</>

  if (mode === 'loading') {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="w-8 h-8 border-2 border-white/40 border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-screen text-white px-8">
      <h2 className="text-2xl font-semibold mb-2">
        {mode === 'setup' ? 'Set Your PIN' : 'Enter PIN'}
      </h2>
      <p className="text-white/50 text-sm mb-8">
        {mode === 'setup' ? 'Choose a 4-digit PIN to protect your diary' : 'Enter your 4-digit PIN'}
      </p>

      {error && <p className="text-red-400 text-sm mb-4">{error}</p>}

      <input
        type="password"
        inputMode="numeric"
        maxLength={4}
        pattern="\d{4}"
        value={pin}
        onChange={e => { setPin(e.target.value.replace(/\D/g, '')); setError('') }}
        className="w-32 text-center text-2xl tracking-widest bg-white/10 border border-white/20 rounded-lg py-3 mb-4 text-white placeholder-white/30 focus:outline-none focus:border-white/50"
        placeholder="••••"
        autoFocus
      />

      {mode === 'setup' && (
        <input
          type="password"
          inputMode="numeric"
          maxLength={4}
          pattern="\d{4}"
          value={confirmPin}
          onChange={e => { setConfirmPin(e.target.value.replace(/\D/g, '')); setError('') }}
          className="w-32 text-center text-2xl tracking-widest bg-white/10 border border-white/20 rounded-lg py-3 mb-6 text-white placeholder-white/30 focus:outline-none focus:border-white/50"
          placeholder="••••"
        />
      )}

      <button
        onClick={mode === 'setup' ? handleSetPin : handleVerifyPin}
        disabled={pin.length !== 4 || (mode === 'setup' && confirmPin.length !== 4)}
        className="px-8 py-3 bg-amber-500/30 border border-amber-400/50 rounded-lg text-amber-200 hover:bg-amber-500/40 transition disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {mode === 'setup' ? 'Set PIN' : 'Unlock'}
      </button>
    </div>
  )
}
