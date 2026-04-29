// API client — implemented in step 7
export const getSessionContext = async () => ({ is_first_run: true })
export const startSession = async () => ({ session_id: '', signed_url: '' })
export const completeSession = async (_id: string, _transcript: unknown[]) => {}
export const getSettings = async () => ({})
