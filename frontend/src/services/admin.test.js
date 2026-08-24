import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from './api'
import {
  createClass,
  createPlan,
  deleteClass,
  deletePlan,
  downloadReport,
  fetchClasses,
  fetchCurrentUser,
  fetchPlans,
  fetchReport,
  login,
  updateClass,
  updatePlan,
} from './admin'

vi.mock('./api', () => ({
  default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

describe('admin service', () => {
  beforeEach(() => {
    vi.mocked(api.get).mockReset()
    vi.mocked(api.post).mockReset()
    vi.mocked(api.patch).mockReset()
    vi.mocked(api.delete).mockReset()
  })

  it('posts credentials to the login endpoint', async () => {
    api.post.mockResolvedValue({ data: { access: 'jwt' } })

    await expect(login({ email: 'a@b.com', password: 'x' })).resolves.toEqual({ access: 'jwt' })
    expect(api.post).toHaveBeenCalledWith('/auth/login/', { email: 'a@b.com', password: 'x' })
  })

  it('reads the current user', async () => {
    api.get.mockResolvedValue({ data: { role: 'admin' } })

    await expect(fetchCurrentUser()).resolves.toEqual({ role: 'admin' })
    expect(api.get).toHaveBeenCalledWith('/users/me/')
  })

  it('lists plans with filters and runs the plan CRUD calls', async () => {
    api.get.mockResolvedValue({ data: [] })
    api.post.mockResolvedValue({ data: { id: 1 } })
    api.patch.mockResolvedValue({ data: { id: 1 } })
    api.delete.mockResolvedValue({ data: null })

    await fetchPlans({ is_active: true })
    await createPlan({ name: 'Premium' })
    await updatePlan(1, { name: 'Gold' })
    await deletePlan(1)

    expect(api.get).toHaveBeenCalledWith('/planes/', { params: { is_active: true } })
    expect(api.post).toHaveBeenCalledWith('/planes/', { name: 'Premium' })
    expect(api.patch).toHaveBeenCalledWith('/planes/1/', { name: 'Gold' })
    expect(api.delete).toHaveBeenCalledWith('/planes/1/')
  })

  it('lists classes with default filters and runs the class CRUD calls', async () => {
    api.get.mockResolvedValue({ data: [] })
    api.post.mockResolvedValue({ data: { id: 2 } })
    api.patch.mockResolvedValue({ data: { id: 2 } })
    api.delete.mockResolvedValue({ data: null })

    await fetchClasses()
    await createClass({ name: 'Yoga' })
    await updateClass(2, { name: 'Spinning' })
    await deleteClass(2)

    expect(api.get).toHaveBeenCalledWith('/clases/', { params: {} })
    expect(api.post).toHaveBeenCalledWith('/clases/', { name: 'Yoga' })
    expect(api.patch).toHaveBeenCalledWith('/clases/2/', { name: 'Spinning' })
    expect(api.delete).toHaveBeenCalledWith('/clases/2/')
  })

  it('requests a report as json', async () => {
    api.get.mockResolvedValue({ data: { rows: [] } })

    await expect(fetchReport({ type: 'morosidad' })).resolves.toEqual({ rows: [] })
    expect(api.get).toHaveBeenCalledWith('/reportes/', { params: { type: 'morosidad' } })
  })

  it('downloads an excel export as a blob and revokes the object url', async () => {
    const blob = new Blob(['x'])
    api.get.mockResolvedValue({ data: blob })
    const createObjectURL = vi.fn(() => 'blob:report')
    const revokeObjectURL = vi.fn()
    vi.stubGlobal('URL', { createObjectURL, revokeObjectURL })
    const clickSpy = vi
      .spyOn(HTMLAnchorElement.prototype, 'click')
      .mockImplementation(() => {})

    await downloadReport({ type: 'facturacion', export: 'excel' })

    expect(api.get).toHaveBeenCalledWith('/reportes/', {
      params: { type: 'facturacion', export: 'excel' },
      responseType: 'blob',
    })
    expect(createObjectURL).toHaveBeenCalledWith(blob)
    expect(clickSpy).toHaveBeenCalled()
    expect(revokeObjectURL).toHaveBeenCalledWith('blob:report')
    expect(document.querySelector('a')).toBeNull()

    clickSpy.mockRestore()
    vi.unstubAllGlobals()
  })

  it('names the pdf export with the pdf extension', async () => {
    api.get.mockResolvedValue({ data: new Blob(['x']) })
    vi.stubGlobal('URL', { createObjectURL: () => 'blob:report', revokeObjectURL: vi.fn() })
    let downloadName = ''
    const clickSpy = vi
      .spyOn(HTMLAnchorElement.prototype, 'click')
      .mockImplementation(function click() {
        downloadName = this.download
      })

    await downloadReport({ type: 'asistencia', export: 'pdf' })

    expect(downloadName).toBe('asistencia.pdf')

    clickSpy.mockRestore()
    vi.unstubAllGlobals()
  })
})
