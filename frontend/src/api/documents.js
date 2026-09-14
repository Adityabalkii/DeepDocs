import apiClient from './client'

export async function uploadDocument(file) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await apiClient.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return response.data
}

export async function listDocuments() {
  const response = await apiClient.get('/documents')
  return response.data
}

export async function askQuestion(question, nResults = 5, doubtMode = false) {
  const response = await apiClient.post('/qa/ask', {
    question,
    n_results: nResults,
    doubt_mode: doubtMode,
  })
  return response.data
}

export async function summarizeDocument(documentId, mode = 'tldr') {
  const response = await apiClient.post(
    `/documents/${documentId}/summarize`,
    null,
    { params: { mode } }
  )
  return response.data
}

export async function compareDocuments(documentIds) {
  const response = await apiClient.post('/documents/compare', {
    document_ids: documentIds,
  })
  return response.data
}

export async function signup(email, password) {
  const response = await apiClient.post('/auth/signup', { email, password })
  return response.data
}

export async function login(email, password) {
  const response = await apiClient.post('/auth/login', { email, password })
  return response.data
}

export async function getQuiz(documentId) {
  const response = await apiClient.get(`/documents/${documentId}/quiz`)
  return response.data
}

export async function getMindmap(documentId) {
  const response = await apiClient.get(`/documents/${documentId}/mindmap`)
  return response.data
}