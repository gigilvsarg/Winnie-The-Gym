import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const interceptors = {
  request: [],
  response: [],
}

const axiosInstance = {
  interceptors: {
    request: { use: (onFulfilled, onRejected) => interceptors.request.push({ onFulfilled, onRejected }) },
    response: { use: (onFulfilled, onRejected) => interceptors.response.push({ onFulfilled, onRejected }) },
  },
}

const create = vi.fn(() => axiosInstance)

vi.mock('axios', () => ({
  default: { create: (...args) => create(...args) },
}))

async function loadApi() {
  interceptors.request = []
  interceptors.response = []
  create.mockClear()
  vi.resetModules()
  const module = await import('./api')
  return module.default
}

describe('api client', () => {
  let api

  beforeEach(async () => {
    api = await loadApi()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('is the axios instance created with the default relative baseURL', () => {
    expect(api).toBe(axiosInstance)
    expect(create).toHaveBeenCalledWith({ baseURL: '/api' })
  })

  it('registers one request and one response interceptor', () => {
    expect(interceptors.request).toHaveLength(1)
    expect(interceptors.response).toHaveLength(1)
  })

  describe('request interceptor', () => {
    const run = (config) => interceptors.request[0].onFulfilled(config)

    it('attaches the stored token as a bearer header', () => {
      localStorage.setItem('access_token', 'abc123')

      expect(run({ headers: {} }).headers.Authorization).toBe('Bearer abc123')
    })

    it('leaves the headers untouched when no token is stored', () => {
      expect(run({ headers: {} }).headers).toEqual({})
    })

    it('returns the same config object it received', () => {
      const config = { headers: {}, url: '/members/' }

      expect(run(config)).toBe(config)
    })
  })

  describe('response interceptor', () => {
    const onFulfilled = () => interceptors.response[0].onFulfilled
    const onRejected = () => interceptors.response[0].onRejected

    it('passes successful responses through unchanged', () => {
      const response = { status: 200, data: { status: 'ok' } }

      expect(onFulfilled()(response)).toBe(response)
    })

    it('clears the token and redirects to login on 401', async () => {
      const location = { href: '/admin' }
      vi.stubGlobal('location', location)
      localStorage.setItem('access_token', 'expired')
      const error = { response: { status: 401 } }

      await expect(onRejected()(error)).rejects.toBe(error)
      expect(localStorage.getItem('access_token')).toBeNull()
      expect(location.href).toBe('/login')
    })

    it('keeps the token and does not redirect on other status codes', async () => {
      const location = { href: '/admin' }
      vi.stubGlobal('location', location)
      localStorage.setItem('access_token', 'still-valid')
      const error = { response: { status: 500 } }

      await expect(onRejected()(error)).rejects.toBe(error)
      expect(localStorage.getItem('access_token')).toBe('still-valid')
      expect(location.href).toBe('/admin')
    })

    it('rejects network errors without a response object', async () => {
      const location = { href: '/admin' }
      vi.stubGlobal('location', location)
      const error = new Error('Network Error')

      await expect(onRejected()(error)).rejects.toBe(error)
      expect(location.href).toBe('/admin')
    })
  })
})
