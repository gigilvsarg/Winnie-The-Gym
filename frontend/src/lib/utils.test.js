import { describe, expect, it } from 'vitest'
import { apiErrorMessage, cn } from './utils'

describe('cn', () => {
  it('joins multiple class names', () => {
    expect(cn('px-2', 'text-sm')).toBe('px-2 text-sm')
  })

  it('drops falsy values', () => {
    expect(cn('px-2', false, null, undefined, '', 'text-sm')).toBe('px-2 text-sm')
  })

  it('supports conditional objects and arrays', () => {
    expect(cn(['flex', 'gap-2'], { hidden: false, 'items-center': true })).toBe(
      'flex gap-2 items-center'
    )
  })

  it('keeps the last class when tailwind utilities conflict', () => {
    expect(cn('p-2', 'p-4')).toBe('p-4')
    expect(cn('text-gray-500', 'text-red-600')).toBe('text-red-600')
  })

  it('does not merge classes from different tailwind groups', () => {
    expect(cn('px-2', 'py-4')).toBe('px-2 py-4')
  })

  it('lets a conditional override win over a base class', () => {
    const isActive = true

    expect(cn('bg-white', isActive && 'bg-green-500')).toBe('bg-green-500')
  })

  it('returns an empty string with no arguments', () => {
    expect(cn()).toBe('')
  })
})

describe('apiErrorMessage', () => {
  const FALLBACK = 'No pudimos guardar los cambios.'

  it('uses the DRF detail message', () => {
    const error = { response: { data: { detail: ['El plan tiene suscripciones asociadas.'] } } }

    expect(apiErrorMessage(error, FALLBACK)).toBe('El plan tiene suscripciones asociadas.')
  })

  it('uses the first field error when there is no detail', () => {
    const error = { response: { data: { max_capacity: ['Ya hay 3 reservas.'] } } }

    expect(apiErrorMessage(error, FALLBACK)).toBe('Ya hay 3 reservas.')
  })

  it('accepts a plain string value', () => {
    const error = { response: { data: { detail: 'Sin permisos.' } } }

    expect(apiErrorMessage(error, FALLBACK)).toBe('Sin permisos.')
  })

  it('accepts a string body', () => {
    expect(apiErrorMessage({ response: { data: 'Bad Gateway' } }, FALLBACK)).toBe('Bad Gateway')
  })

  it('falls back for network errors, empty bodies and unusable values', () => {
    expect(apiErrorMessage(new Error('Network Error'), FALLBACK)).toBe(FALLBACK)
    expect(apiErrorMessage(undefined, FALLBACK)).toBe(FALLBACK)
    expect(apiErrorMessage({ response: { data: '' } }, FALLBACK)).toBe(FALLBACK)
    expect(apiErrorMessage({ response: { data: {} } }, FALLBACK)).toBe(FALLBACK)
    expect(apiErrorMessage({ response: { data: { count: 3, empty: [] } } }, FALLBACK)).toBe(
      FALLBACK,
    )
  })
})
