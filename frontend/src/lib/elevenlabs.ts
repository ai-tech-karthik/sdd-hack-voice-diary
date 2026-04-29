// Re-export useConversation from @11labs/react for convenience.
// ConversationWidget imports directly from @11labs/react, but this module
// can be used by other consumers that want the hook with typed options.
export { useConversation } from '@11labs/react'
export type { HookOptions } from '@11labs/react'
