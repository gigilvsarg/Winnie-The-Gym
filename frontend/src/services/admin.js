import api from './api'

export const login = (credentials) =>
  api.post('/auth/login/', credentials).then((res) => res.data)

export const fetchCurrentUser = () => api.get('/users/me/').then((res) => res.data)

export const fetchPlans = (filters = {}) =>
  api.get('/planes/', { params: filters }).then((res) => res.data)

export const createPlan = (plan) => api.post('/planes/', plan).then((res) => res.data)

export const updatePlan = (id, plan) => api.patch(`/planes/${id}/`, plan).then((res) => res.data)

export const deletePlan = (id) => api.delete(`/planes/${id}/`)

export const fetchClasses = (filters = {}) =>
  api.get('/clases/', { params: filters }).then((res) => res.data)

export const createClass = (gymClass) => api.post('/clases/', gymClass).then((res) => res.data)

export const updateClass = (id, gymClass) =>
  api.patch(`/clases/${id}/`, gymClass).then((res) => res.data)

export const deleteClass = (id) => api.delete(`/clases/${id}/`)

export const fetchReport = (filters) =>
  api.get('/reportes/', { params: filters }).then((res) => res.data)

export const downloadReport = async (filters) => {
  const response = await api.get('/reportes/', {
    params: filters,
    responseType: 'blob',
  })

  const extension = filters.export === 'pdf' ? 'pdf' : 'xlsx'
  const url = URL.createObjectURL(response.data)
  const link = document.createElement('a')
  link.href = url
  link.download = `${filters.type}.${extension}`
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}
