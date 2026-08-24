import { create } from 'zustand'

const TOKEN_KEY = 'access_token'

export const useAuthStore = create((set) => ({
  token: localStorage.getItem(TOKEN_KEY),
  login: (token) => {
    localStorage.setItem(TOKEN_KEY, token)
    set({ token })
  },
  logout: () => {
    localStorage.removeItem(TOKEN_KEY)
    set({ token: null })
  },
}))
