import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import ReportesPage from './ReportesPage'
import {
  downloadReport,
  fetchClasses,
  fetchPlans,
  fetchReport,
} from '../../services/admin'
import { renderWithProviders } from '../../test/utils'

vi.mock('../../services/admin', () => ({
  fetchReport: vi.fn(),
  fetchPlans: vi.fn(),
  fetchClasses: vi.fn(),
  downloadReport: vi.fn(),
}))

const OVERDUE = {
  title: 'Reporte de morosidad',
  columns: [
    { key: 'member', label: 'Socio' },
    { key: 'plan', label: 'Plan' },
    { key: 'days_overdue', label: 'Atraso' },
  ],
  rows: [{ member: 'Lu P', plan: 'Premium', days_overdue: 12 }],
  totals: { socios_morosos: 34, monto_adeudado: '412000.00' },
}

describe('<ReportesPage />', () => {
  beforeEach(() => {
    vi.mocked(fetchReport).mockReset()
    vi.mocked(downloadReport).mockReset()
    vi.mocked(fetchPlans).mockResolvedValue([{ id: 1, name: 'Premium' }])
    vi.mocked(fetchClasses).mockResolvedValue([{ id: 7, name: 'Funcional' }])
  })

  it('renders the overdue report with its totals and rows', async () => {
    fetchReport.mockResolvedValue(OVERDUE)

    renderWithProviders(<ReportesPage />)

    expect(screen.getByText('Generando reporte...')).toBeInTheDocument()

    expect(await screen.findByText('Reporte de morosidad')).toBeInTheDocument()
    expect(screen.getByText('socios morosos')).toBeInTheDocument()
    expect(screen.getByText('34')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: 'Socio' })).toBeInTheDocument()
    expect(screen.getByRole('cell', { name: 'Lu P' })).toBeInTheDocument()
    expect(fetchReport).toHaveBeenCalledWith(
      expect.objectContaining({ type: 'morosidad' }),
    )
  })

  it('reports a failure generating the report', async () => {
    fetchReport.mockRejectedValue(new Error('500'))

    renderWithProviders(<ReportesPage />)

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos generar el reporte.')
  })

  it('shows an empty state when the report has no rows', async () => {
    fetchReport.mockResolvedValue({ ...OVERDUE, rows: [], totals: {} })

    renderWithProviders(<ReportesPage />)

    expect(
      await screen.findByText('Sin resultados para los filtros elegidos.'),
    ).toBeInTheDocument()
  })

  it('filters the billing report by plan', async () => {
    fetchReport.mockResolvedValue({ ...OVERDUE, title: 'Reporte de facturación' })

    renderWithProviders(<ReportesPage />)

    await userEvent.click(screen.getByRole('button', { name: 'Facturación' }))
    await userEvent.selectOptions(await screen.findByLabelText('Plan'), '1')

    await waitFor(() =>
      expect(fetchReport).toHaveBeenCalledWith(
        expect.objectContaining({ type: 'facturacion', plan: '1' }),
      ),
    )
  })

  it('swaps the plan filter for the class filter on the attendance report', async () => {
    fetchReport.mockResolvedValue({ ...OVERDUE, title: 'Reporte de asistencia' })

    renderWithProviders(<ReportesPage />)

    await userEvent.click(screen.getByRole('button', { name: 'Asistencia' }))

    expect(screen.queryByLabelText('Plan')).not.toBeInTheDocument()
    await userEvent.selectOptions(await screen.findByLabelText('Clase'), '7')

    await waitFor(() =>
      expect(fetchReport).toHaveBeenCalledWith(
        expect.objectContaining({ type: 'asistencia', gym_class: '7' }),
      ),
    )
  })

  it('applies the date range filters', async () => {
    fetchReport.mockResolvedValue(OVERDUE)

    renderWithProviders(<ReportesPage />)

    await userEvent.clear(screen.getByLabelText('Desde'))
    await userEvent.type(screen.getByLabelText('Desde'), '2026-01-01')

    await waitFor(() =>
      expect(fetchReport).toHaveBeenCalledWith(
        expect.objectContaining({ date_from: '2026-01-01' }),
      ),
    )
  })

  it('exports the report to pdf and excel', async () => {
    fetchReport.mockResolvedValue(OVERDUE)
    downloadReport.mockResolvedValue(undefined)

    renderWithProviders(<ReportesPage />)

    await userEvent.click(screen.getByRole('button', { name: 'Exportar PDF' }))
    await userEvent.click(screen.getByRole('button', { name: 'Exportar Excel' }))

    expect(downloadReport).toHaveBeenCalledWith(
      expect.objectContaining({ type: 'morosidad', export: 'pdf' }),
    )
    expect(downloadReport).toHaveBeenCalledWith(
      expect.objectContaining({ type: 'morosidad', export: 'excel' }),
    )
  })

  it('shows an error when the export fails', async () => {
    fetchReport.mockResolvedValue(OVERDUE)
    downloadReport.mockRejectedValue(new Error('500'))

    renderWithProviders(<ReportesPage />)

    await userEvent.click(screen.getByRole('button', { name: 'Exportar PDF' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'No pudimos generar la exportación.',
    )
  })
})
