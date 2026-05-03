import api from './index'

export function getPatients(params = {}) {
  return api.get('/patients', { params })
}

export function getPatient(id) {
  return api.get(`/patients/${id}`)
}

export function createPatient(data) {
  return api.post('/patients', data)
}

export function updatePatient(id, data) {
  return api.put(`/patients/${id}`, data)
}

export function getPatientHistory(id) {
  return api.get(`/patients/${id}/history`)
}
