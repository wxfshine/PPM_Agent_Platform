import axios from 'axios'

const API_BASE = '/api/v1'

const instance = axios.create({
  baseURL: API_BASE,
  timeout: 30000
})

let isRefreshing = false
let failedQueue = []

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

const refreshToken = async () => {
  const refreshToken = localStorage.getItem('refresh_token')
  if (!refreshToken) {
    return Promise.reject(new Error('No refresh token'))
  }
  try {
    const response = await axios.post(`${API_BASE}/users/refresh-token`, {
      refresh_token: refreshToken
    })
    if (response.data.success) {
      const newToken = response.data.data.token
      const newRefreshToken = response.data.data.refresh_token
      localStorage.setItem('token', newToken)
      localStorage.setItem('refresh_token', newRefreshToken)
      instance.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
      return newToken
    }
    throw new Error('Refresh failed')
  } catch (err) {
    localStorage.removeItem('token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('userInfo')
    delete instance.defaults.headers.common['Authorization']
    window.location.href = '/login'
    return Promise.reject(err)
  }
}

instance.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error)
)

instance.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config
    if (error.response && error.response.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        }).then(token => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          return instance(originalRequest)
        }).catch(err => Promise.reject(err))
      }

      originalRequest._retry = true
      isRefreshing = true

      try {
        const newToken = await refreshToken()
        processQueue(null, newToken)
        originalRequest.headers.Authorization = `Bearer ${newToken}`
        return instance(originalRequest)
      } catch (err) {
        processQueue(err, null)
        return Promise.reject(err)
      } finally {
        isRefreshing = false
      }
    }
    return Promise.reject(error)
  }
)

export default instance
