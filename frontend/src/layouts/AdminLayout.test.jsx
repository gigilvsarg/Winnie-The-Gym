import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import AdminLayout from './AdminLayout'
import { fetchCurrentUser } from '../services/admin'
import { useAuthStore } from '../stores/authStore'
import { renderWithProviders } from '../test/utils'

vi.mock('../services/admin', () => ({
  fetchCurrentUser: vi.fn(),
}))

function renderLayout() {
  return renderWithProviders(
    <Routes>
      <Route path="/admin" element={<AdminLayout />}>
        <Route path="planes" element={<p>contenido de planes</p>} />
      </Route>
      <Route path="/login" element={<p>pantalla de login</p>} />
    </Routes>,
    { route: '/admin/planes' },
  )
}

describe('<AdminLayout />', () => {
  beforeEach(() => {
    vi.mocked(fetchCurrentUser).mockReset()
    useAuthStore.setState({ token: 'jwt' })
  })

  it('redirects to the login screen when there is no token', () => {
    useAuthStore.setState({ token: null })

    renderLayout()

    expect(screen.getByText('pantalla de login')).toBeInTheDocument()
    expect(fetchCurrentUser).not.toHaveBeenCalled()
  })

  it('shows a loading state while the session is resolved', () => {
    fetchCurrentUser.mockReturnValue(new Promise(() => {}))

    renderLayout()

    expect(screen.getByText('Cargando backoffice...')).toBeInTheDocument()
  })

  it('reports an invalid session when the request fails', async () => {
    fetchCurrentUser.mockRejectedValue(new Error('401'))

    renderLayout()

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No pudimos validar tu sesión.',
    )
  })

  it('blocks non-admin roles', async () => {
    fetchCurrentUser.mockResolvedValue({ email: 'socio@winnie.com', role: 'member' })

    renderLayout()

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Solo un administrador puede acceder al backoffice.',
    )
    expect(screen.queryByText('contenido de planes')).not.toBeInTheDocument()
  })

  it('renders the navigation and the nested route for admins', async () => {
    fetchCurrentUser.mockResolvedValue({ email: 'admin@winnie.com', role: 'admin' })

    renderLayout()

    expect(await screen.findByText('contenido de planes')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Membresías' })).toHaveAttribute(
      'href',
      '/admin/planes',
    )
    expect(screen.getByRole('link', { name: 'Clases' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Reportes' })).toBeInTheDocument()
    expect(screen.getByText('admin@winnie.com')).toBeInTheDocument()
  })

  it('logs out and goes back to the login screen', async () => {
    fetchCurrentUser.mockResolvedValue({ email: 'admin@winnie.com', role: 'admin' })

    renderLayout()

    await userEvent.click(await screen.findByRole('button', { name: 'Salir' }))

    await waitFor(() => expect(useAuthStore.getState().token).toBeNull())
    expect(screen.getByText('pantalla de login')).toBeInTheDocument()
  })
})
