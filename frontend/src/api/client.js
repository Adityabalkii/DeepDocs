import axios from 'axios'

const API_BASE_URL = 'http://127.0.0.1:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
})

// Attach the auth token to every outgoing request, if one exists.
// This runs before every single API call, so individual functions in
// api/documents.js never need to think about auth headers themselves.
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('deepdocs_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export default apiClient