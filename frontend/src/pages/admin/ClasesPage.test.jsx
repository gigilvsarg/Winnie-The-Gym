import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import ClasesPage from './ClasesPage'
import { createClass, deleteClass, fetchClasses, updateClass } from '../../services/admin'
import { renderWithProviders } from '../../test/utils'

vi.mock('../../services/admin', () => ({
  fetchClasses: vi.fn(),
  createClass: vi.fn(),
  updateClass: vi.fn(),
  deleteClass: vi.fn(),
}))

const FUNCIONAL = {
  id: 1,
  name: 'Funcional',
  description: 'Entrenamiento funcional',
  instructor: 'Ana Ruiz',
  weekday: 0,
  weekday_display: 'Lunes',
  start_time: '18:00:00',
  end_time: '19:00:00',
  max_capacity: 20,
  booked_slots: 6,
  available_slots: 14,
  is_active: true,
}

const SPINNING = {
  id: 2,
  name: 'Spinning',
  description: '',
  instructor: 'Leo Paz',
  weekday: 2,
  weekday_display: 'Miércoles',
  start_time: '20:00:00',
  end_time: '21:00:00',
  max_capacity: 12,
  booked_slots: 12,
  available_slots: 0,
  is_active: false,
}

describe('<ClasesPage />', () => {
  beforeEach(() => {
    vi.mocked(fetchClasses).mockReset()
    vi.mocked(createClass).mockReset()
    vi.mocked(updateClass).mockReset()
    vi.mocked(deleteClass).mockReset()
  })

  it('lists the classes with their schedule and occupancy', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL, SPINNING])

    renderWithProviders(<ClasesPage />)

    expect(screen.getByText('Cargando clases...')).toBeInTheDocument()

    expect(await screen.findByText('Funcional')).toBeInTheDocument()
    expect(screen.getByText('Lunes · 18:00-19:00')).toBeInTheDocument()
    expect(screen.getByText('6/20 reservados')).toBeInTheDocument()
    expect(screen.getByText('12/12 reservados')).toBeInTheDocument()
    expect(screen.getByText('Inactiva')).toBeInTheDocument()
    expect(fetchClasses).toHaveBeenCalledWith({})
  })

  it('reports a failure loading the classes', async () => {
    fetchClasses.mockRejectedValue(new Error('500'))

    renderWithProviders(<ClasesPage />)

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos cargar las clases.')
  })

  it('filters by weekday and by search text', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL])

    renderWithProviders(<ClasesPage />)

    await screen.findByText('Funcional')
    await userEvent.click(screen.getByRole('button', { name: 'Miércoles' }))

    await waitFor(() => expect(fetchClasses).toHaveBeenCalledWith({ weekday: '2' }))

    await userEvent.type(screen.getByLabelText('Buscar clase'), 'spin')

    await waitFor(() =>
      expect(fetchClasses).toHaveBeenCalledWith({ weekday: '2', search: 'spin' }),
    )
  })

  it('shows an empty state for a filter without results', async () => {
    fetchClasses.mockResolvedValue([])

    renderWithProviders(<ClasesPage />)

    expect(await screen.findByText('No hay clases para este filtro.')).toBeInTheDocument()
  })

  it('validates the schedule before creating a class', async () => {
    fetchClasses.mockResolvedValue([])

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: '+ Nueva clase' }))
    await userEvent.type(screen.getByLabelText('Nombre'), 'Yoga')
    await userEvent.type(screen.getByLabelText('Instructor'), 'Sol Díaz')
    await userEvent.type(screen.getByLabelText('Hora de inicio'), '19:00')
    await userEvent.type(screen.getByLabelText('Hora de fin'), '18:00')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    expect(
      await screen.findByText('La hora de fin debe ser posterior a la de inicio'),
    ).toBeInTheDocument()
    expect(createClass).not.toHaveBeenCalled()
  })

  it('creates a class with its capacity', async () => {
    fetchClasses.mockResolvedValue([])
    createClass.mockResolvedValue({ id: 9 })

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: '+ Nueva clase' }))
    await userEvent.type(screen.getByLabelText('Nombre'), 'Yoga')
    await userEvent.type(screen.getByLabelText('Instructor'), 'Sol Díaz')
    await userEvent.selectOptions(screen.getByLabelText('Día'), '3')
    await userEvent.clear(screen.getByLabelText('Cupo máximo'))
    await userEvent.type(screen.getByLabelText('Cupo máximo'), '15')
    await userEvent.type(screen.getByLabelText('Hora de inicio'), '09:00')
    await userEvent.type(screen.getByLabelText('Hora de fin'), '10:00')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    await waitFor(() =>
      expect(createClass).toHaveBeenCalledWith({
        name: 'Yoga',
        description: '',
        instructor: 'Sol Díaz',
        weekday: 3,
        start_time: '09:00',
        end_time: '10:00',
        max_capacity: 15,
      }),
    )
  })

  it('edits a class with its current values preloaded', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL])
    updateClass.mockResolvedValue(FUNCIONAL)

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Editar' }))
    expect(screen.getByLabelText('Hora de inicio')).toHaveValue('18:00')

    await userEvent.clear(screen.getByLabelText('Cupo máximo'))
    await userEvent.type(screen.getByLabelText('Cupo máximo'), '25')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    await waitFor(() =>
      expect(updateClass).toHaveBeenCalledWith(1, expect.objectContaining({ max_capacity: 25 })),
    )
  })

  it('shows the API error when the class cannot be saved', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL])
    updateClass.mockRejectedValue(new Error('400'))

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Editar' }))
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos guardar la clase.')
  })

  it('surfaces the error when a class with reservations cannot be deleted', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL])
    deleteClass.mockRejectedValue(new Error('400'))

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Borrar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos borrar la clase')
    expect(deleteClass).toHaveBeenCalledWith(1)
  })

  it('shows the capacity message the backend sent', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL])
    updateClass.mockRejectedValue({
      response: {
        status: 400,
        data: { max_capacity: ['Ya hay 3 reservas para la próxima clase: el cupo no puede ser menor.'] },
      },
    })

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Editar' }))
    await userEvent.clear(screen.getByLabelText('Cupo máximo'))
    await userEvent.type(screen.getByLabelText('Cupo máximo'), '2')
    await userEvent.click(screen.getByRole('button', { name: 'Guardar' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Ya hay 3 reservas para la próxima clase: el cupo no puede ser menor.',
    )
  })

  it('deletes a class without reservations', async () => {
    fetchClasses.mockResolvedValue([FUNCIONAL])
    deleteClass.mockResolvedValue(undefined)

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: 'Borrar' }))

    await waitFor(() => expect(deleteClass).toHaveBeenCalledWith(1))
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('closes the form with the cancel action', async () => {
    fetchClasses.mockResolvedValue([])

    renderWithProviders(<ClasesPage />)

    await userEvent.click(await screen.findByRole('button', { name: '+ Nueva clase' }))
    await userEvent.click(screen.getByRole('button', { name: 'Cancelar' }))

    expect(screen.queryByLabelText('Instructor')).not.toBeInTheDocument()
  })
})
