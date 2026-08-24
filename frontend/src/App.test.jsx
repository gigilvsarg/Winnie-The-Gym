import { screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import App from './App'
import { renderWithProviders } from './test/utils'

vi.mock('./components/Test', () => ({
  default: () => <div data-testid="test-screen" />,
}))

vi.mock('./layouts/AdminLayout', () => ({
  default: () => <div data-testid="admin-layout" />,
}))

vi.mock('./pages/LoginPage', () => ({
  default: () => <div data-testid="login-screen" />,
}))

describe('<App />', () => {
  it('renders the login route', () => {
    renderWithProviders(<App />, { route: '/login' })

    expect(screen.getByTestId('login-screen')).toBeInTheDocument()
  })

  it('keeps the health-check screen available', () => {
    renderWithProviders(<App />, { route: '/estado' })

    expect(screen.getByTestId('test-screen')).toBeInTheDocument()
  })

  it('redirects the root path to the plans panel', () => {
    renderWithProviders(<App />, { route: '/' })

    expect(screen.getByTestId('admin-layout')).toBeInTheDocument()
  })

  it('renders the admin layout for the backoffice routes', () => {
    renderWithProviders(<App />, { route: '/admin/reportes' })

    expect(screen.getByTestId('admin-layout')).toBeInTheDocument()
  })
})
