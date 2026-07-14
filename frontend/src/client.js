import axios from 'axios'

// Centralized backend URL — defined once here, not scattered across
// every component that needs to make an API call.
const API_BASE_URL = 'http://127.0.0.1:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
})

export default apiClient