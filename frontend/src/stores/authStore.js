import { create } from 'zustand'

const TOKEN_KEY = 'access_token'
const REFRESH_KEY = 'refresh_token'

export const useAuthStore = create((set) => ({
  token: localStorage.getItem(TOKEN_KEY),
  login: (token, refresh) => {
    localStorage.setItem(TOKEN_KEY, token)
    if (refresh) {
      localStorage.setItem(REFRESH_KEY, refresh)
    }
    set({ token })
  },
  logout: () => {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(REFRESH_KEY)
    set({ token: null })
  },
}))
