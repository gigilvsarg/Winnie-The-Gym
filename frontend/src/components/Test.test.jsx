import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import Test from './Test'
import api from '../services/api'

vi.mock('../services/api', () => ({
  default: { get: vi.fn() },
}))

function renderTest() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retryDelay: 0, gcTime: 0 } },
  })

  return render(
    <QueryClientProvider client={queryClient}>
      <Test />
    </QueryClientProvider>
  )
}

describe('<Test />', () => {
  beforeEach(() => {
    vi.mocked(api.get).mockReset()
  })

  it('shows the connecting state while the health query is pending', () => {
    api.get.mockReturnValue(new Promise(() => {}))

    renderTest()

    expect(screen.getByText('Conectando...')).toBeInTheDocument()
    expect(screen.queryByText('Online')).not.toBeInTheDocument()
    expect(screen.queryByText('Sin conexión')).not.toBeInTheDocument()
  })

  it('queries the health endpoint of the API', () => {
    api.get.mockReturnValue(new Promise(() => {}))

    renderTest()

    expect(api.get).toHaveBeenCalledWith('/health/')
  })

  it('shows the online state and the payload when the API responds', async () => {
    const data = { status: 'ok', service: 'winnie-the-gym-api', version: '0.1.0' }
    api.get.mockResolvedValue({ data })

    renderTest()

    expect(await screen.findByText('Online')).toBeInTheDocument()
    expect(screen.getByText(/winnie-the-gym-api/)).toBeInTheDocument()
    expect(screen.queryByText('Conectando...')).not.toBeInTheDocument()
  })

  it('shows the offline state and a hint when the request fails', async () => {
    api.get.mockRejectedValue(new Error('Network Error'))

    renderTest()

    expect(await screen.findByText('Sin conexión')).toBeInTheDocument()
    expect(screen.getByText('localhost:8000')).toBeInTheDocument()
    expect(screen.queryByText('Online')).not.toBeInTheDocument()
  })

  it('always renders the heading and the system status card', () => {
    api.get.mockReturnValue(new Promise(() => {}))

    renderTest()

    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('Winnie The Gym')
    expect(screen.getByRole('heading', { level: 2 })).toHaveTextContent('Estado del sistema')
    expect(screen.getByText('API Backend')).toBeInTheDocument()
  })
})
