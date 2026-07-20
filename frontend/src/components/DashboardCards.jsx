import React from 'react'
import { AlertTriangle, Gauge, Timer, ShieldCheck } from 'lucide-react'

function Card({ icon: Icon, label, value, sub, accent }) {
  return (
    <div className="bg-sentinel-panel border border-sentinel-border rounded-xl p-5 flex items-start justify-between">
      <div>
        <p className="text-xs uppercase tracking-wide text-gray-400">{label}</p>
        <p className="text-3xl font-bold mt-2 text-white">{value}</p>
        {sub && <p className="text-xs text-gray-500 mt-1">{sub}</p>}
      </div>
      <div className={`p-2 rounded-lg ${accent}`}>
        <Icon size={20} className="text-white" />
      </div>
    </div>
  )
}

export default function DashboardCards({ summary }) {
  if (!summary) return null

  const riskColor =
    summary.risk_score >= 80 ? 'bg-sentinel-critical' :
    summary.risk_score >= 60 ? 'bg-sentinel-high' :
    summary.risk_score >= 35 ? 'bg-sentinel-medium' : 'bg-sentinel-low'

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      <Card
        icon={AlertTriangle}
        label="Active Threats"
        value={summary.active_threats}
        sub={`${summary.critical_threats} critical`}
        accent="bg-sentinel-high"
      />
      <Card
        icon={Gauge}
        label="Organization Risk Score"
        value={`${summary.risk_score}`}
        sub="out of 100"
        accent={riskColor}
      />
      <Card
        icon={Timer}
        label="MTTD"
        value={`${summary.mttd_minutes}m`}
        sub="Mean Time To Detect"
        accent="bg-sentinel-accent"
      />
      <Card
        icon={ShieldCheck}
        label="MTTR"
        value={`${summary.mttr_minutes}m`}
        sub="Mean Time To Respond"
        accent="bg-emerald-600"
      />
    </div>
  )
}