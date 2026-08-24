import { describe, expect, it } from 'vitest'
import { cn } from './utils'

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
