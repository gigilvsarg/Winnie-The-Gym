import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import LoginPage from './LoginPage'
import { login } from '../services/admin'
import { useAuthStore } from '../stores/authStore'
import { renderWithProviders } from '../test/utils'

vi.mock('../services/admin', () => ({
  login: vi.fn(),
}))

const navigate = vi.fn()

vi.mock('react-router-dom', async (importOriginal) => ({
  ...(await importOriginal()),
  useNavigate: () => navigate,
}))

describe('<LoginPage />', () => {
  beforeEach(() => {
    vi.mocked(login).mockReset()
    navigate.mockReset()
    useAuthStore.setState({ token: null })
  })

  it('validates the credentials before calling the API', async () => {
    renderWithProviders(<LoginPage />)

    await userEvent.type(screen.getByLabelText('Email'), 'no-es-un-email')
    await userEvent.click(screen.getByRole('button', { name: 'Ingresar' }))

    expect(await screen.findByText('Ingresá un email válido')).toBeInTheDocument()
    expect(screen.getByText('Ingresá tu contraseña')).toBeInTheDocument()
    expect(login).not.toHaveBeenCalled()
  })

  it('stores the token and enters the backoffice', async () => {
    login.mockResolvedValue({ access: 'jwt-abc' })

    renderWithProviders(<LoginPage />)

    await userEvent.type(screen.getByLabelText('Email'), 'admin@winnie.com')
    await userEvent.type(screen.getByLabelText('Contraseña'), 'secret')
    await userEvent.click(screen.getByRole('button', { name: 'Ingresar' }))

    await waitFor(() => expect(useAuthStore.getState().token).toBe('jwt-abc'))
    expect(login).toHaveBeenCalledWith(
      { email: 'admin@winnie.com', password: 'secret' },
      expect.anything(),
    )
    expect(navigate).toHaveBeenCalledWith('/admin/planes')
  })

  it('shows an error when the credentials are rejected', async () => {
    login.mockRejectedValue(new Error('401'))

    renderWithProviders(<LoginPage />)

    await userEvent.type(screen.getByLabelText('Email'), 'admin@winnie.com')
    await userEvent.type(screen.getByLabelText('Contraseña'), 'mala')
    await userEvent.click(screen.getByRole('button', { name: 'Ingresar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos iniciar sesión.')
    expect(navigate).not.toHaveBeenCalled()
  })
})
