import axios from 'axios'

const apiPython = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 60000, // Python tasks like import might take longer
})

// Request interceptor to add token (if Python needs it, usually same token)
apiPython.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiPython.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    return Promise.reject(error)
  }
)

export default apiPython
