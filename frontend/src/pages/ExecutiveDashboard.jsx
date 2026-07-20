import React, { useEffect, useState, useCallback } from 'react'
import { Loader2, RefreshCw, Play } from 'lucide-react'
import api from '../api.js'

import DashboardCards from '../components/DashboardCards.jsx'
import ThreatTimeline from '../components/ThreatTimeline.jsx'
import MitreHeatmap from '../components/MitreHeatmap.jsx'
import RiskTrend from '../components/RiskTrend.jsx'
import AttackGraph from '../components/AttackGraph.jsx'
import IncidentPanel from '../components/IncidentPanel.jsx'
import ThreatIntelPanel from '../components/ThreatIntelPanel.jsx'

export default function ExecutiveDashboard() {
  const [summary, setSummary] = useState(null)
  const [threats, setThreats] = useState([])
  const [topology, setTopology] = useState({ nodes: [], edges: [] })
  const [simResult, setSimResult] = useState(null)
  const [entryAsset, setEntryAsset] = useState('WS-701')
  const [loading, setLoading] = useState(true)
  const [simLoading, setSimLoading] = useState(false)

  const loadAll = useCallback(async () => {
    setLoading(true)
    try {
      const [s, t, topo] = await Promise.all([
        api.dashboardSummary(30),
        api.listThreats({ limit: 50 }),
        api.topology(),
      ])
      setSummary(s)
      setThreats(t.filter((x) => x.status !== 'resolved'))
      setTopology(topo)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAll()
    const interval = setInterval(loadAll, 30000)
    return () => clearInterval(interval)
  }, [loadAll])

  async function runSimulation() {
    setSimLoading(true)
    try {
      const result = await api.simulateAttack({ entry_asset: entryAsset, max_hops: 5 })
      setSimResult(result)
    } finally {
      setSimLoading(false)
    }
  }

  if (loading && !summary) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400">
        <Loader2 className="animate-spin mr-2" /> Loading SentinelAI dashboard...
      </div>
    )
  }

  const highlightPath = simResult?.attack_paths?.[0]?.path || []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-white">Executive Overview</h2>
        <button
          onClick={loadAll}
          className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-white border border-sentinel-border rounded-lg px-3 py-1.5"
        >
          <RefreshCw size={13} /> Refresh
        </button>
      </div>

      <DashboardCards summary={summary} />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <ThreatTimeline data={summary?.threat_timeline || []} />
        <RiskTrend data={summary?.risk_trend || []} />
      </div>

      <MitreHeatmap data={summary?.mitre_heatmap || []} />

      {/* Cyber Digital Twin */}
      <div className="bg-sentinel-panel border border-sentinel-border rounded-xl p-5">
        <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
          <h3 className="text-sm font-semibold text-gray-200">Cyber Digital Twin — Attack Path Simulation</h3>
          <div className="flex items-center gap-2">
            <select
              value={entryAsset}
              onChange={(e) => setEntryAsset(e.target.value)}
              className="bg-sentinel-bg border border-sentinel-border rounded-lg px-2 py-1.5 text-xs text-gray-200"
            >
              {topology.nodes.map((n) => (
                <option key={n.id} value={n.id}>{n.id} — {n.name}</option>
              ))}
            </select>
            <button
              onClick={runSimulation}
              disabled={simLoading}
              className="flex items-center gap-1 text-xs bg-sentinel-accent/20 text-sentinel-accent border border-sentinel-accent/40 rounded-lg px-3 py-1.5 hover:bg-sentinel-accent/30 disabled:opacity-50"
            >
              {simLoading ? <Loader2 size={13} className="animate-spin" /> : <Play size={13} />}
              Simulate Compromise
            </button>
          </div>
        </div>

        <AttackGraph nodes={topology.nodes} edges={topology.edges} highlightPath={highlightPath} />

        {simResult && !simResult.error && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
            <div className="border border-sentinel-border rounded-lg p-4 bg-sentinel-bg/50">
              <p className="text-xs text-gray-400">Blast Radius Score</p>
              <p className="text-2xl font-bold text-sentinel-critical mt-1">{simResult.blast_radius_score}</p>
              <p className="text-[11px] text-gray-500 mt-1">{simResult.reachable_count} assets reachable</p>
            </div>
            <div className="border border-sentinel-border rounded-lg p-4 bg-sentinel-bg/50 md:col-span-2">
              <p className="text-xs text-gray-400 mb-2">Top Attack Paths</p>
              <div className="space-y-1.5">
                {simResult.attack_paths?.map((p, i) => (
                  <p key={i} className="text-xs text-gray-300 font-mono">
                    {p.path.join(' → ')} <span className="text-gray-500">({p.hops} hops, criticality {p.criticality})</span>
                  </p>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <IncidentPanel threats={threats} onRefresh={loadAll} />
        <ThreatIntelPanel />
      </div>
    </div>
  )
}