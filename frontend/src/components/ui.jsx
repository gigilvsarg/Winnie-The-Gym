import { forwardRef } from 'react'
import { cn } from '../lib/utils'

const BUTTON_VARIANTS = {
  primary: 'bg-brand text-white hover:bg-brand/90',
  secondary: 'bg-ink-600 text-gray-200 border border-white/10 hover:bg-ink-600/70',
  ghost: 'text-gray-400 hover:text-white',
  danger: 'bg-ink-600 text-red-400 border border-red-500/30 hover:bg-red-500/10',
}

export function Button({ variant = 'primary', className, type = 'button', ...props }) {
  return (
    <button
      type={type}
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors disabled:opacity-50',
        BUTTON_VARIANTS[variant],
        className,
      )}
      {...props}
    />
  )
}

export function Card({ className, accent = false, ...props }) {
  return (
    <div
      className={cn(
        'rounded-xl bg-ink-700 border border-white/10 p-5',
        accent && 'border-brand/70 border-l-2 border-l-brand',
        className,
      )}
      {...props}
    />
  )
}

export function PageHeader({ title, subtitle, actions }) {
  return (
    <div className="flex items-start justify-between gap-4 mb-6">
      <div>
        <h1 className="text-2xl font-bold text-white">{title}</h1>
        {subtitle && <p className="text-sm text-gray-500 mt-1">{subtitle}</p>}
      </div>
      {actions && <div className="flex items-center gap-2">{actions}</div>}
    </div>
  )
}

export function Label({ className, ...props }) {
  return (
    <label
      className={cn('block text-[11px] uppercase tracking-widest text-gray-500 mb-1', className)}
      {...props}
    />
  )
}

const CONTROL_CLASS =
  'w-full rounded-lg bg-ink-600 border border-white/10 px-3 py-2 text-sm text-white placeholder:text-gray-600 focus:border-brand focus:outline-none'

export const Input = forwardRef(function Input({ className, ...props }, ref) {
  return <input ref={ref} className={cn(CONTROL_CLASS, className)} {...props} />
})

export const Select = forwardRef(function Select({ className, ...props }, ref) {
  return <select ref={ref} className={cn(CONTROL_CLASS, className)} {...props} />
})

export const Textarea = forwardRef(function Textarea({ className, ...props }, ref) {
  return <textarea ref={ref} className={cn(CONTROL_CLASS, className)} rows={3} {...props} />
})

export function Field({ label, htmlFor, error, children }) {
  return (
    <div>
      <Label htmlFor={htmlFor}>{label}</Label>
      {children}
      {error && <p className="mt-1 text-xs text-red-400">{error}</p>}
    </div>
  )
}

const BADGE_TONES = {
  neutral: 'bg-ink-600 text-gray-300',
  brand: 'bg-brand-soft text-brand',
  warning: 'bg-yellow-400/10 text-yellow-400',
  danger: 'bg-red-500/10 text-red-400',
  success: 'bg-emerald-500/10 text-emerald-400',
}

export function Badge({ tone = 'neutral', className, ...props }) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
        BADGE_TONES[tone],
        className,
      )}
      {...props}
    />
  )
}

export function Chip({ active = false, className, ...props }) {
  return (
    <button
      type="button"
      className={cn(
        'rounded-full px-4 py-1.5 text-sm transition-colors',
        active ? 'bg-brand text-white' : 'bg-ink-600 text-gray-400 hover:text-white',
        className,
      )}
      {...props}
    />
  )
}

const STAT_TONES = {
  brand: 'text-brand',
  warning: 'text-yellow-400',
  success: 'text-emerald-400',
  info: 'text-sky-400',
  neutral: 'text-white',
}

export function Stat({ label, value, tone = 'neutral' }) {
  return (
    <Card className="p-4">
      <p className="text-[11px] uppercase tracking-widest text-gray-500">{label}</p>
      <p className={cn('mt-2 text-3xl font-mono font-semibold', STAT_TONES[tone])}>{value}</p>
    </Card>
  )
}
