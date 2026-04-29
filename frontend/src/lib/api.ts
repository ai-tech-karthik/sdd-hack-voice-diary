const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) throw new Error(`API error ${res.status}: ${path}`)
  return res.json() as Promise<T>
}

export interface KnownPerson {
  name: string
  relationship: string
}

export interface SessionContext {
  is_first_run: boolean
  user_name?: string
  agent_name?: string
  yesterday_followups?: string
  known_people: KnownPerson[]
  conversation_duration_min: number
  prayer_duration_min: number
  failed_job_notification?: string
}

export interface StartSessionResponse {
  session_id: string
  signed_url: string
}

export const getSessionContext = (): Promise<SessionContext> =>
  apiFetch('/sessions/context')

export const startSession = (): Promise<StartSessionResponse> =>
  apiFetch('/sessions/start', { method: 'POST', body: JSON.stringify({}) })

export const completeSession = (id: string, transcript: unknown[]): Promise<void> =>
  apiFetch(`/sessions/${id}/complete`, {
    method: 'POST',
    body: JSON.stringify({ transcript }),
  })

export const getSettings = (): Promise<Record<string, unknown>> =>
  apiFetch('/settings')
