import api from './index'

export function getExamRecords(params = {}) {
  return api.get('/exams/records', { params })
}

export function getExamRecord(id) {
  return api.get(`/exams/records/${id}`)
}

export function createExamRecord(data) {
  return api.post('/exams/records', data)
}

export function updateExamStatus(id, status) {
  return api.put(`/exams/records/${id}/status`, { status })
}

export function getExamResult(id) {
  return api.get(`/exams/results/${id}`)
}

export function updateExamResult(id, data) {
  return api.put(`/exams/results/${id}`, data)
}

export function getExamItems(params = {}) {
  return api.get('/exams/items', { params })
}

export function getExamItem(id) {
  return api.get(`/exams/items/${id}`)
}

export function addItemsToRecord(recordId, itemIds) {
  return api.post(`/exams/records/${recordId}/add-items`, { item_ids: itemIds })
}
