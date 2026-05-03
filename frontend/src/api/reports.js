import api from './index'

export function getReports(params = {}) {
  return api.get('/reports', { params })
}

export function getReport(id) {
  return api.get(`/reports/${id}`)
}

export function generateReport(recordId) {
  return api.post(`/reports/generate/${recordId}`)
}

export function updateReport(id, data) {
  return api.put(`/reports/${id}`, data)
}

export function compareReports(patientId) {
  return api.get(`/reports/compare/${patientId}`)
}
