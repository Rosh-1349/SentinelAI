import React from 'react'

const TACTIC_COLORS = {
  'Initial Access': '#38bdf8',
  'Discovery': '#a78bfa',
  'Lateral Movement': '#f472b6',
  'Collection': '#facc15',
  'Command and Control': '#fb923c',
  'Exfiltration': '#f87171',
  'Impact': '#ef4444',
  'Persistence': '#34d399',
  'Inhibit Response Function': '#f97316',
  'Unknown': '#6b7280',
}

function intensity(count, max) {
  if (max === 0) return 0.15
  return 0.15 + 0.85 * (count / max)
}

export default function MitreHeatmap({ data }) {
  const max = data.length ? Math.max(...data.map(d => d.count)) : 0

  return (
    <div className="bg-sentinel-panel border border-sentinel-border rounded-xl p-5">
      <h3 className="text-sm font-semibold text-gray-200 mb-4">MITRE ATT&CK Heatmap</h3>
      {data.length === 0 ? (
        <p className="text-sm text-gray-500">No technique data yet — investigate some events to populate this.</p>
      ) : (
        <div className="grid grid-cols-3 sm:grid-cols-4 gap-2">
          {data.map((t) => (
            <div
              key={t.technique_id}
              className="rounded-lg p-3 border border-sentinel-border"
              style={{ backgroundColor: TACTIC_COLORS[t.tactic] || '#6b7280', opacity: intensity(t.count, max) }}
              title={`${t.name} (${t.tactic})`}
            >
              <p className="text-[11px] font-mono text-white/90">{t.technique_id}</p>
              <p className="text-xs text-white font-medium truncate">{t.name}</p>
              <p className="text-[11px] text-white/80 mt-1">{t.count} occurrence{t.count !== 1 ? 's' : ''}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}