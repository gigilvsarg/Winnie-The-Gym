import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs) {
  return twMerge(clsx(inputs))
}

/** Pulls the DRF error message out of an axios error, falling back to a generic one. */
export function apiErrorMessage(error, fallback) {
  const data = error && error.response ? error.response.data : null

  if (typeof data === 'string' && data) {
    return data
  }

  if (data && typeof data === 'object') {
    for (const value of Object.values(data)) {
      if (typeof value === 'string' && value) {
        return value
      }
      if (Array.isArray(value) && typeof value[0] === 'string' && value[0]) {
        return value[0]
      }
    }
  }

  return fallback
}
