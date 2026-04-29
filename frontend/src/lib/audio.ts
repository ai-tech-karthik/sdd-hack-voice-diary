// Place a royalty-free flute.mp3 (~5 min) in frontend/public/ before testing

let audioInstance: HTMLAudioElement | null = null

export function play(src: string = '/flute.mp3'): void {
  if (audioInstance) {
    audioInstance.pause()
    audioInstance = null
  }
  audioInstance = new Audio(src)
  audioInstance.loop = false
  audioInstance.play().catch(err => {
    console.warn('Audio play failed:', err)
  })
}

export function stop(): void {
  if (audioInstance) {
    audioInstance.pause()
    audioInstance.currentTime = 0
    audioInstance = null
  }
}

export function onEnd(callback: () => void): void {
  if (audioInstance) {
    audioInstance.addEventListener('ended', callback, { once: true })
  }
}

export function getDuration(): number {
  if (audioInstance && !isNaN(audioInstance.duration)) {
    return audioInstance.duration
  }
  return 300 // default 5 minutes in seconds
}
