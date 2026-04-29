import { useEffect, useState, useRef } from 'react'
import type { ComponentType } from 'react'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface GraphNode {
  id: string
  label: string
  type: string
}

interface GraphLink {
  source: string
  target: string
  label?: string
  score?: number
}

interface GraphData {
  nodes: GraphNode[]
  links: GraphLink[]
}

interface ForceGraphProps {
  graphData: GraphData
  width: number
  height: number
  nodeColor: (node: unknown) => string
  nodeLabel: (node: unknown) => string
  linkLabel: (link: unknown) => string
  backgroundColor: string
  nodeRelSize: number
}

const NODE_COLORS: Record<string, string> = {
  user: '#F59E0B',
  person: '#6366F1',
  domain: '#10B981',
  event: '#A855F7',
  sentiment: '#64748B',
}

const SENTIMENT_COLORS: Record<string, string> = {
  happy: '#F59E0B',
  neutral: '#64748B',
  sad: '#F43F5E',
}

function getNodeColor(node: GraphNode): string {
  if (node.type === 'sentiment') {
    return SENTIMENT_COLORS[node.label.toLowerCase()] || '#64748B'
  }
  return NODE_COLORS[node.type] || '#FFFFFF'
}

export default function PersonaGraph() {
  const [graphData, setGraphData] = useState<GraphData | null>(null)
  const [loading, setLoading] = useState(true)
  const containerRef = useRef<HTMLDivElement>(null)
  const [dimensions, setDimensions] = useState({ width: 600, height: 500 })

  useEffect(() => {
    fetch(`${API_BASE}/persona/graph`)
      .then(r => r.json())
      .then((data: GraphData) => {
        setGraphData(data)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  useEffect(() => {
    const updateDims = () => {
      if (containerRef.current) {
        setDimensions({
          width: containerRef.current.clientWidth || 600,
          height: 500,
        })
      }
    }
    updateDims()
    window.addEventListener('resize', updateDims)
    return () => window.removeEventListener('resize', updateDims)
  }, [])

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="w-6 h-6 border-2 border-white/40 border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  if (!graphData || graphData.nodes.length === 0) {
    return (
      <p className="text-white/50 text-center max-w-sm">
        Your persona graph will grow as you complete diary sessions — check back after a few nights.
      </p>
    )
  }

  return (
    <div ref={containerRef} className="w-full">
      <ForceGraphWrapper graphData={graphData} dimensions={dimensions} />
    </div>
  )
}

function ForceGraphWrapper({
  graphData,
  dimensions,
}: {
  graphData: GraphData
  dimensions: { width: number; height: number }
}) {
  const [ForceGraph, setForceGraph] = useState<ComponentType<ForceGraphProps> | null>(null)

  useEffect(() => {
    import('react-force-graph').then(mod => {
      setForceGraph(() => mod.ForceGraph2D as unknown as ComponentType<ForceGraphProps>)
    })
  }, [])

  if (!ForceGraph) {
    return (
      <div className="flex justify-center py-12">
        <div className="w-6 h-6 border-2 border-white/40 border-t-white rounded-full animate-spin" />
      </div>
    )
  }

  return (
    <ForceGraph
      graphData={graphData}
      width={dimensions.width}
      height={dimensions.height}
      nodeColor={(node) => getNodeColor(node as GraphNode)}
      nodeLabel={(node) => (node as GraphNode).label}
      linkLabel={(link) => (link as GraphLink).label || ''}
      backgroundColor="rgba(0,0,0,0)"
      nodeRelSize={6}
    />
  )
}
