import { beforeEach, describe, expect, it } from 'vitest'
import { useAuthStore } from './authStore'

describe('authStore', () => {
  beforeEach(() => {
    localStorage.clear()
    useAuthStore.setState({ token: null })
  })

  it('persists the token on login', () => {
    useAuthStore.getState().login('jwt-123')

    expect(useAuthStore.getState().token).toBe('jwt-123')
    expect(localStorage.getItem('access_token')).toBe('jwt-123')
  })

  it('persists the refresh token when the API returns one', () => {
    useAuthStore.getState().login('jwt-123', 'refresh-123')

    expect(localStorage.getItem('refresh_token')).toBe('refresh-123')
  })

  it('clears both tokens on logout', () => {
    useAuthStore.getState().login('jwt-123', 'refresh-123')
    useAuthStore.getState().logout()

    expect(useAuthStore.getState().token).toBeNull()
    expect(localStorage.getItem('access_token')).toBeNull()
    expect(localStorage.getItem('refresh_token')).toBeNull()
  })
})
