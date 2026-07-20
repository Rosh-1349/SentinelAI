import React from 'react'
import ExecutiveDashboard from './pages/ExecutiveDashboard.jsx'
import { ShieldAlert } from 'lucide-react'

export default function App() {
  return (
    <div className="min-h-screen bg-sentinel-bg text-gray-200">
      <header className="border-b border-sentinel-border bg-sentinel-panel px-6 py-4 flex items-center justify-between sticky top-0 z-10">
        <div className="flex items-center gap-3">
          <ShieldAlert className="text-sentinel-accent" size={28} />
          <div>
            <h1 className="text-xl font-bold tracking-tight text-white">SentinelAI</h1>
            <p className="text-xs text-gray-400">Agentic Cyber Resilience Platform for Critical National Infrastructure</p>
          </div>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-400">
          <span className="w-2 h-2 rounded-full bg-sentinel-low animate-pulse" />
          Operational
        </div>
      </header>
      <main className="p-6 max-w-[1600px] mx-auto">
        <ExecutiveDashboard />
      </main>
    </div>
  )
}