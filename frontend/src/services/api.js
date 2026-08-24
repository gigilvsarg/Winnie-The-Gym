import axios from 'axios'

let storageErrorLogged = false

const logStorageError = (error) => {
  if (!storageErrorLogged) {
    console.warn('Unable to access local storage', error)
    storageErrorLogged = true
  }
}

const getToken = () => {
  try {
    return localStorage.getItem('access_token')
  } catch (error) {
    logStorageError(error)
    return null
  }
}

const removeToken = () => {
  try {
    localStorage.removeItem('access_token')
  } catch (error) {
    logStorageError(error)
  }
}

const isAuthEndpoint = (url = '') => {
  const path = new URL(url, window.location.origin).pathname
  return ['/auth/login', '/auth/registration', '/auth/token/refresh']
    .some((endpoint) => path.includes(endpoint))
}

const getServerMessage = (data) => {
  if (typeof data === 'string') return data
  if (!data || typeof data !== 'object') return null
  if (typeof data.detail === 'string') return data.detail
  if (typeof data.message === 'string') return data.message
  if (typeof data.error === 'string') return data.error
  return null
}

const normalizeError = (error) => {
  const status = error.response?.status
  const message = error.response
    ? getServerMessage(error.response.data) || `Request failed with status ${status}`
    : error.code === 'ECONNABORTED'
      ? 'The request timed out'
      : 'Unable to connect to the server'
  const normalizedError = new Error(message, { cause: error })

  normalizedError.status = status
  normalizedError.details = error.response?.data
  normalizedError.response = error.response
  normalizedError.isNetworkError = !error.response
  return normalizedError
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
})

api.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (
      error.response?.status === 401
      && !isAuthEndpoint(error.config?.url)
      && window.location.pathname !== '/login'
    ) {
      removeToken()
      window.location.href = '/login'
    }
    return Promise.reject(normalizeError(error))
  }
)

export default api
