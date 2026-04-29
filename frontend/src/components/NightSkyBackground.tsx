import { useEffect, useRef, type ReactNode } from 'react'

interface Props {
  children?: ReactNode
}

export default function NightSkyBackground({ children }: Props) {
  const starsCanvasRef = useRef<HTMLCanvasElement>(null)
  const particlesCanvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const starsCanvas = starsCanvasRef.current
    const particlesCanvas = particlesCanvasRef.current
    if (!starsCanvas || !particlesCanvas) return

    const resize = () => {
      starsCanvas.width = window.innerWidth
      starsCanvas.height = window.innerHeight
      particlesCanvas.width = window.innerWidth
      particlesCanvas.height = window.innerHeight
    }
    resize()
    window.addEventListener('resize', resize)

    // Stars
    const starsCtx = starsCanvas.getContext('2d')!
    const stars = Array.from({ length: 150 }, () => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      radius: Math.random() * 1.5 + 0.3,
      alpha: Math.random(),
      delta: (Math.random() - 0.5) * 0.01,
    }))

    // Particles
    const particlesCtx = particlesCanvas.getContext('2d')!
    const particles = Array.from({ length: 25 }, () => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight + window.innerHeight,
      vx: (Math.random() - 0.5) * 0.4,
      vy: -(Math.random() * 0.6 + 0.2),
      radius: Math.random() * 2 + 1,
      alpha: Math.random() * 0.5 + 0.1,
      trail: [] as { x: number; y: number }[],
    }))

    let animId: number
    const animate = () => {
      // Stars
      starsCtx.clearRect(0, 0, starsCanvas.width, starsCanvas.height)
      stars.forEach(s => {
        s.alpha += s.delta
        if (s.alpha <= 0 || s.alpha >= 1) s.delta = -s.delta
        s.alpha = Math.max(0, Math.min(1, s.alpha))
        starsCtx.beginPath()
        starsCtx.arc(s.x, s.y, s.radius, 0, Math.PI * 2)
        starsCtx.fillStyle = `rgba(255, 255, 240, ${s.alpha})`
        starsCtx.fill()
      })

      // Particles
      particlesCtx.clearRect(0, 0, particlesCanvas.width, particlesCanvas.height)
      particles.forEach(p => {
        p.trail.push({ x: p.x, y: p.y })
        if (p.trail.length > 12) p.trail.shift()

        p.x += p.vx
        p.y += p.vy

        // Reset when off screen
        if (p.y < -10) {
          p.x = Math.random() * particlesCanvas.width
          p.y = particlesCanvas.height + 10
          p.trail = []
        }

        // Draw glow trail
        p.trail.forEach((pt, i) => {
          const trailAlpha = (i / p.trail.length) * p.alpha * 0.6
          particlesCtx.beginPath()
          particlesCtx.arc(pt.x, pt.y, p.radius * (i / p.trail.length), 0, Math.PI * 2)
          particlesCtx.fillStyle = `rgba(251, 191, 36, ${trailAlpha})`
          particlesCtx.fill()
        })

        // Draw particle head with glow
        particlesCtx.beginPath()
        const gradient = particlesCtx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.radius * 3)
        gradient.addColorStop(0, `rgba(251, 191, 36, ${p.alpha})`)
        gradient.addColorStop(1, 'rgba(251, 191, 36, 0)')
        particlesCtx.arc(p.x, p.y, p.radius * 3, 0, Math.PI * 2)
        particlesCtx.fillStyle = gradient
        particlesCtx.fill()
      })

      animId = requestAnimationFrame(animate)
    }
    animate()

    return () => {
      cancelAnimationFrame(animId)
      window.removeEventListener('resize', resize)
    }
  }, [])

  return (
    <div
      className="relative w-full min-h-screen overflow-hidden"
      style={{ background: 'linear-gradient(to bottom, #0a0a1a, #0d0d2b, #1a0a2e)' }}
    >
      <canvas ref={starsCanvasRef} className="absolute inset-0 pointer-events-none" />
      <canvas ref={particlesCanvasRef} className="absolute inset-0 pointer-events-none" />
      <div className="relative z-10 w-full min-h-screen">
        {children}
      </div>
    </div>
  )
}
