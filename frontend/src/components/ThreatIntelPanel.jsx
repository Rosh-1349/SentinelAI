import React, { useState } from 'react'
import { Search, Loader2, BookOpen } from 'lucide-react'
import api from '../api.js'

export default function ThreatIntelPanel() {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)

  async function runQuery(e) {
    e.preventDefault()
    if (!query.trim()) return
    setLoading(true)
    try {
      const res = await api.queryThreatIntel(query)
      setResult(res)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-sentinel-panel border border-sentinel-border rounded-xl p-5">
      <h3 className="text-sm font-semibold text-gray-200 mb-4 flex items-center gap-2">
        <BookOpen size={16} className="text-sentinel-accent" />
        RAG Threat Intelligence
      </h3>
      <form onSubmit={runQuery} className="flex gap-2 mb-4">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask about a TTP, actor, or vulnerability class..."
          className="flex-1 bg-sentinel-bg border border-sentinel-border rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-sentinel-accent"
        />
        <button
          type="submit"
          disabled={loading}
          className="flex items-center gap-1 bg-sentinel-accent/20 text-sentinel-accent border border-sentinel-accent/40 rounded-lg px-3 py-2 text-sm hover:bg-sentinel-accent/30 disabled:opacity-50"
        >
          {loading ? <Loader2 size={14} className="animate-spin" /> : <Search size={14} />}
          Ask
        </button>
      </form>

      {result && (
        <div className="space-y-3">
          <p className="text-sm text-gray-300">{result.answer}</p>
          {result.sources?.map((s, i) => (
            <div key={i} className="border border-sentinel-border rounded-lg p-3 bg-sentinel-bg/50">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold text-white">{s.title}</p>
                {s.relevance != null && <span className="text-[10px] text-gray-500">relevance {s.relevance}</span>}
              </div>
              <p className="text-[11px] text-gray-500 mb-1">{s.source}</p>
              <p className="text-xs text-gray-400">{s.snippet}...</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}