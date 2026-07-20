import React, { useState } from 'react'
import { ShieldOff, Wifi, FileText, Loader2 } from 'lucide-react'
import api from '../api.js'

const SEVERITY_COLOR = {
  critical: 'bg-sentinel-critical/20 text-sentinel-critical border-sentinel-critical/40',
  high: 'bg-sentinel-high/20 text-sentinel-high border-sentinel-high/40',
  medium: 'bg-sentinel-medium/20 text-sentinel-medium border-sentinel-medium/40',
  low: 'bg-sentinel-low/20 text-sentinel-low border-sentinel-low/40',
}

export default function IncidentPanel({ threats, onRefresh }) {
  const [busyId, setBusyId] = useState(null)
  const [report, setReport] = useState(null)

  async function runAction(threat, actionType) {
    setBusyId(`${threat.id}-${actionType}`)
    try {
      const target = actionType === 'block_ip' ? threat.source_ip : threat.target_asset
      const result = await api.executeAction({ threat_id: threat.id, action_type: actionType, target })
      if (actionType === 'generate_report') {
        setReport(result.details?.report_markdown || 'Report generated.')
      }
      onRefresh?.()
    } finally {
      setBusyId(null)
    }
  }

  return (
    <div className="bg-sentinel-panel border border-sentinel-border rounded-xl p-5">
      <h3 className="text-sm font-semibold text-gray-200 mb-4">Active Threats — Autonomous Incident Response</h3>
      <div className="space-y-3 max-h-[420px] overflow-y-auto pr-1">
        {threats.length === 0 && <p className="text-sm text-gray-500">No active threats.</p>}
        {threats.map((t) => (
          <div key={t.id} className="border border-sentinel-border rounded-lg p-4 bg-sentinel-bg/50">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className={`text-[10px] uppercase font-semibold border rounded px-2 py-0.5 ${SEVERITY_COLOR[t.severity]}`}>
                    {t.severity}
                  </span>
                  <span className="text-[11px] text-gray-500">risk {t.risk_score}</span>
                  <span className="text-[11px] text-gray-500">· {t.status}</span>
                </div>
                <p className="text-sm text-white font-medium">{t.title}</p>
                <p className="text-xs text-gray-400 mt-1">
                  Actor: <span className="text-gray-300">{t.threat_actor}</span> · Confidence {Math.round(t.confidence * 100)}%
                </p>
                {t.mitre_techniques?.length > 0 && (
                  <p className="text-[11px] text-gray-500 mt-1 font-mono">{t.mitre_techniques.join(', ')}</p>
                )}
              </div>
              <div className="flex flex-col gap-1.5 shrink-0">
                <button
                  onClick={() => runAction(t, 'block_ip')}
                  disabled={busyId === `${t.id}-block_ip`}
                  className="flex items-center gap-1 text-[11px] bg-sentinel-critical/20 text-sentinel-critical border border-sentinel-critical/40 rounded px-2 py-1 hover:bg-sentinel-critical/30 disabled:opacity-50"
                >
                  {busyId === `${t.id}-block_ip` ? <Loader2 size={12} className="animate-spin" /> : <ShieldOff size={12} />}
                  Block IP
                </button>
                <button
                  onClick={() => runAction(t, 'isolate_endpoint')}
                  disabled={busyId === `${t.id}-isolate_endpoint`}
                  className="flex items-center gap-1 text-[11px] bg-sentinel-high/20 text-sentinel-high border border-sentinel-high/40 rounded px-2 py-1 hover:bg-sentinel-high/30 disabled:opacity-50"
                >
                  {busyId === `${t.id}-isolate_endpoint` ? <Loader2 size={12} className="animate-spin" /> : <Wifi size={12} />}
                  Isolate
                </button>
                <button
                  onClick={() => runAction(t, 'generate_report')}
                  disabled={busyId === `${t.id}-generate_report`}
                  className="flex items-center gap-1 text-[11px] bg-sentinel-accent/20 text-sentinel-accent border border-sentinel-accent/40 rounded px-2 py-1 hover:bg-sentinel-accent/30 disabled:opacity-50"
                >
                  {busyId === `${t.id}-generate_report` ? <Loader2 size={12} className="animate-spin" /> : <FileText size={12} />}
                  Report
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {report && (
        <div className="mt-4 border border-sentinel-border rounded-lg p-4 bg-sentinel-bg">
          <div className="flex items-center justify-between mb-2">
            <p className="text-xs font-semibold text-gray-300">Generated Incident Report</p>
            <button onClick={() => setReport(null)} className="text-xs text-gray-500 hover:text-gray-300">close</button>
          </div>
          <pre className="text-[11px] text-gray-300 whitespace-pre-wrap font-mono">{report}</pre>
        </div>
      )}
    </div>
  )
}