import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

const client = axios.create({ baseURL: API_BASE, timeout: 15000 })

export const api = {
  dashboardSummary: (days = 14) => client.get(`/dashboard/summary?days=${days}`).then(r => r.data),

  listThreats: (params = {}) => client.get('/threats', { params }).then(r => r.data),
  investigateEvent: (event) => client.post('/threats/investigate', event).then(r => r.data).catch(e => e.response?.data),
  updateThreatStatus: (id, status) => client.patch(`/threats/${id}/status?status=${status}`).then(r => r.data),

  listEvents: (params = {}) => client.get('/anomaly/events', { params }).then(r => r.data),
  trainBaseline: () => client.post('/anomaly/train').then(r => r.data),
  scoreEvent: (event) => client.post('/anomaly/score', event).then(r => r.data),

  listVulnerabilities: (params = {}) => client.get('/vulnerabilities', { params }).then(r => r.data),

  executeAction: (payload) => client.post('/incident-response/execute', payload).then(r => r.data),
  listActions: (threatId) => client.get('/incident-response/actions', { params: threatId ? { threat_id: threatId } : {} }).then(r => r.data),
  irState: () => client.get('/incident-response/state').then(r => r.data),

  topology: () => client.get('/digital-twin/topology').then(r => r.data),
  simulateAttack: (payload) => client.post('/digital-twin/simulate', payload).then(r => r.data),

  mitreTechniques: () => client.get('/mitre/techniques').then(r => r.data),
  mitreHeatmap: () => client.get('/mitre/heatmap').then(r => r.data),

  queryThreatIntel: (query, top_k = 4) => client.post('/threat-intel/query', { query, top_k }).then(r => r.data),
  seedThreatIntel: () => client.post('/threat-intel/seed').then(r => r.data),

  riskOverview: () => client.get('/risk/overview').then(r => r.data),
  riskByAsset: () => client.get('/risk/by-asset').then(r => r.data),
  riskTrend: (days = 14) => client.get(`/risk/trend?days=${days}`).then(r => r.data),
}

export default api