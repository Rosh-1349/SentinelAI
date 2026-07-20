import React, { useState, useMemo } from 'react'

const ZONE_COLORS = {
  'Level-1-Control': '#ef4444',
  'Level-2-Supervisory': '#f97316',
  'Level-3-Operations': '#eab308',
  'DMZ': '#a78bfa',
  'Level-4-Enterprise': '#38bdf8',
}

function layoutNodes(nodes) {
  const zones = [...new Set(nodes.map(n => n.zone))]
  const zoneIndex = Object.fromEntries(zones.map((z, i) => [z, i]))
  const zoneCounts = {}
  return nodes.map((n) => {
    const zi = zoneIndex[n.zone] ?? 0
    zoneCounts[n.zone] = (zoneCounts[n.zone] || 0)
    const idxInZone = zoneCounts[n.zone]++
    const x = 90 + zi * 170
    const y = 60 + idxInZone * 90
    return { ...n, x, y }
  })
}

export default function AttackGraph({ nodes, edges, highlightPath = [] }) {
  const [hovered, setHovered] = useState(null)
  const positioned = useMemo(() => layoutNodes(nodes), [nodes])
  const posById = Object.fromEntries(positioned.map(n => [n.id, n]))
  const height = Math.max(320, Math.max(...Object.values(
    positioned.reduce((acc, n) => { acc[n.zone] = (acc[n.zone] || 0) + 1; return acc }, {})
  ), 1) * 90 + 60)

  const highlightSet = new Set()
  for (let i = 0; i < highlightPath.length - 1; i++) {
    highlightSet.add(`${highlightPath[i]}->${highlightPath[i + 1]}`)
  }

  return (
    <div className="bg-sentinel-panel border border-sentinel-border rounded-xl p-5 overflow-x-auto">
      <h3 className="text-sm font-semibold text-gray-200 mb-4">Attack Graph — OT/IT Topology</h3>
      <svg width={900} height={height} className="min-w-[900px]">
        {edges.map((e, i) => {
          const s = posById[e.source], t = posById[e.target]
          if (!s || !t) return null
          const isHighlighted = highlightSet.has(`${e.source}->${e.target}`)
          return (
            <line
              key={i}
              x1={s.x} y1={s.y} x2={t.x} y2={t.y}
              stroke={isHighlighted ? '#ef4444' : '#374151'}
              strokeWidth={isHighlighted ? 2.5 : 1}
              markerEnd="url(#arrow)"
            />
          )
        })}
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#4b5563" />
          </marker>
        </defs>
        {positioned.map((n) => (
          <g key={n.id} onMouseEnter={() => setHovered(n)} onMouseLeave={() => setHovered(null)}>
            <circle
              cx={n.x} cy={n.y} r={hovered?.id === n.id ? 16 : 12}
              fill={ZONE_COLORS[n.zone] || '#6b7280'}
              stroke={highlightPath.includes(n.id) ? '#fff' : '#0a0e17'}
              strokeWidth={highlightPath.includes(n.id) ? 3 : 1.5}
            />
            <text x={n.x} y={n.y + 28} textAnchor="middle" fontSize="10" fill="#d1d5db">
              {n.id}
            </text>
          </g>
        ))}
      </svg>
      {hovered && (
        <div className="mt-2 text-xs text-gray-300 bg-sentinel-bg border border-sentinel-border rounded-lg p-3 inline-block">
          <p className="font-semibold text-white">{hovered.name || hovered.id}</p>
          <p>Type: {hovered.asset_type} · Zone: {hovered.zone}</p>
          <p>Criticality: {hovered.criticality}</p>
        </div>
      )}
      <div className="flex flex-wrap gap-3 mt-4">
        {Object.entries(ZONE_COLORS).map(([zone, color]) => (
          <div key={zone} className="flex items-center gap-1.5 text-[11px] text-gray-400">
            <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: color }} />
            {zone}
          </div>
        ))}
      </div>
    </div>
  )
}