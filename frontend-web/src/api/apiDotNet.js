import axios from 'axios'

const apiDotNet = axios.create({
  baseURL: 'http://localhost:5269/api',
  timeout: 10000,
})

// Request interceptor to add token
apiDotNet.interceptors.request.use(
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
apiDotNet.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    // Handle 401 Unauthorized
    if (error.response && error.response.status === 401) {
      // Redirect to login or clear token
      // window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default apiDotNet
