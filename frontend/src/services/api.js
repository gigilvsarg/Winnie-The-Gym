import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

const REFRESH_URL = '/auth/token/refresh/'

const signOut = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  window.location.href = '/login'
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const request = error.config
    const refresh = localStorage.getItem('refresh_token')

    if (error.response?.status !== 401 || !request || request.url === REFRESH_URL) {
      if (error.response?.status === 401) {
        signOut()
      }
      return Promise.reject(error)
    }

    if (!refresh || request.retriedAfterRefresh) {
      signOut()
      return Promise.reject(error)
    }

    try {
      const { data } = await api.post(REFRESH_URL, { refresh })
      localStorage.setItem('access_token', data.access)
      if (data.refresh) {
        localStorage.setItem('refresh_token', data.refresh)
      }
      request.retriedAfterRefresh = true
      return api(request)
    } catch (refreshError) {
      signOut()
      return Promise.reject(refreshError)
    }
  }
)

export default api
