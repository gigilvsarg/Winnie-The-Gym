import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import PlanesPage from './PlanesPage'
import { createPlan, deletePlan, fetchPlans, updatePlan } from '../../services/admin'
import { renderWithProviders } from '../../test/utils'

vi.mock('../../services/admin', () => ({
  fetchPlans: vi.fn(),
  createPlan: vi.fn(),
  updatePlan: vi.fn(),
  deletePlan: vi.fn(),
}))

const PREMIUM = {
  id: 1,
  name: 'Premium',
  description: 'Pase libre + todas las clases',
  price: '12000.00',
  monthly_price: '12000.00',
  duration_days: 30,
  weekly_class_credits: 5,
  is_active: true,
  active_subscriptions: 680,
}

const ARCHIVED = {
  id: 2,
  name: 'Básico',
  description: 'Pase libre',
  price: '6500.00',
  monthly_price: '6500.00',
  duration_days: 30,
  weekly_class_credits: 3,
  is_active: false,
  active_subscriptions: 412,
}

describe('<PlanesPage />', () => {
  beforeEach(() => {
    vi.mocked(fetchPlans).mockReset()
    vi.mocked(createPlan).mockReset()
    vi.mocked(updatePlan).mockReset()
    vi.mocked(deletePlan).mockReset()
  })

  it('shows the loading state and then the plan cards with their summary', async () => {
    fetchPlans.mockResolvedValue([PREMIUM, ARCHIVED])

    renderWithProviders(<PlanesPage />)

    expect(screen.getByText('Cargando planes...')).toBeInTheDocument()

    expect(await screen.findByText('Premium')).toBeInTheDocument()
    expect(screen.getByText('680 socios')).toBeInTheDocument()
    expect(screen.getByText('Archivado')).toBeInTheDocument()
    expect(screen.getByText('1 planes activos · 1.092 socios')).toBeInTheDocument()
  })

  it('reports a failure loading the plans', async () => {
    fetchPlans.mockRejectedValue(new Error('500'))

    renderWithProviders(<PlanesPage />)

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos cargar los planes.')
  })

  it('renders an empty state when there are no plans', async () => {
    fetchPlans.mockResolvedValue([])

    renderWithProviders(<PlanesPage />)

    expect(await screen.findByText('Todavía no hay planes cargados.')).toBeInTheDocument()
  })

  it('validates the form before creating a plan', async () => {
    fetchPlans.mockResolvedValue([])

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: '+ Nuevo plan' }))
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    expect(await screen.findByText('El nombre es obligatorio')).toBeInTheDocument()
    expect(createPlan).not.toHaveBeenCalled()
  })

  it('creates a plan and closes the form', async () => {
    fetchPlans.mockResolvedValue([])
    createPlan.mockResolvedValue({ id: 3 })

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: '+ Nuevo plan' }))
    await userEvent.type(screen.getByLabelText('Nombre del plan'), 'Gold')
    await userEvent.type(screen.getByLabelText('Precio'), '18000')
    await userEvent.type(screen.getByLabelText('Descripción corta'), 'Plan completo')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    await waitFor(() =>
      expect(createPlan).toHaveBeenCalledWith({
        name: 'Gold',
        description: 'Plan completo',
        price: 18000,
        duration_days: 30,
        weekly_class_credits: 0,
      }),
    )
    await waitFor(() =>
      expect(screen.queryByRole('button', { name: 'Guardar' })).not.toBeInTheDocument(),
    )
  })

  it('edits an existing plan with its current values preloaded', async () => {
    fetchPlans.mockResolvedValue([PREMIUM])
    updatePlan.mockResolvedValue(PREMIUM)

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Editar' }))
    expect(screen.getByLabelText('Nombre del plan')).toHaveValue('Premium')

    await userEvent.clear(screen.getByLabelText('Precio'))
    await userEvent.type(screen.getByLabelText('Precio'), '13000')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    await waitFor(() =>
      expect(updatePlan).toHaveBeenCalledWith(1, expect.objectContaining({ price: 13000 })),
    )
  })

  it('shows the API error when the plan cannot be saved', async () => {
    fetchPlans.mockResolvedValue([])
    createPlan.mockRejectedValue(new Error('400'))

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: '+ Nuevo plan' }))
    await userEvent.type(screen.getByLabelText('Nombre del plan'), 'Gold')
    await userEvent.type(screen.getByLabelText('Precio'), '18000')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos guardar el plan.')
  })

  it('archives an active plan', async () => {
    fetchPlans.mockResolvedValue([PREMIUM])
    updatePlan.mockResolvedValue({ ...PREMIUM, is_active: false })

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Archivar' }))

    await waitFor(() => expect(updatePlan).toHaveBeenCalledWith(1, { is_active: false }))
  })

  it('hides the archive action for inactive plans', async () => {
    fetchPlans.mockResolvedValue([ARCHIVED])

    renderWithProviders(<PlanesPage />)

    await screen.findByText('Básico')
    expect(screen.queryByRole('button', { name: 'Archivar' })).not.toBeInTheDocument()
  })

  it('deletes a plan and surfaces the error when it has subscriptions', async () => {
    fetchPlans.mockResolvedValue([PREMIUM])
    deletePlan.mockRejectedValueOnce(new Error('400'))

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Borrar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos borrar el plan')
    expect(deletePlan).toHaveBeenCalledWith(1)
  })

  it('shows the message the backend sent when the delete is rejected', async () => {
    fetchPlans.mockResolvedValue([PREMIUM])
    deletePlan.mockRejectedValue({
      response: {
        status: 400,
        data: { detail: ['El plan tiene suscripciones asociadas: desactivalo en lugar de borrarlo.'] },
      },
    })

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Borrar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'El plan tiene suscripciones asociadas: desactivalo en lugar de borrarlo.',
    )
  })

  it('clears the error after a successful delete', async () => {
    fetchPlans.mockResolvedValue([PREMIUM])
    deletePlan.mockRejectedValueOnce(new Error('400')).mockResolvedValueOnce(null)

    renderWithProviders(<PlanesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Borrar' }))
    await screen.findByRole('alert')

    await userEvent.click(screen.getByRole('button', { name: 'Borrar' }))

    await waitFor(() => expect(screen.queryByRole('alert')).not.toBeInTheDocument())
  })
})
