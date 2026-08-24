import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import {
  Button,
  Card,
  Chip,
  Field,
  Input,
  PageHeader,
  Select,
  Stat,
} from '../../components/ui'
import { downloadReport, fetchClasses, fetchPlans, fetchReport } from '../../services/admin'

const TYPES = [
  { value: 'morosidad', label: 'Morosidad' },
  { value: 'facturacion', label: 'Facturación' },
  { value: 'asistencia', label: 'Asistencia' },
]

const TOTAL_TONES = ['brand', 'warning', 'success', 'info']

function today() {
  return new Date().toISOString().slice(0, 10)
}

function monthAgo() {
  const date = new Date()
  date.setDate(date.getDate() - 30)
  return date.toISOString().slice(0, 10)
}

function ReportesPage() {
  const [type, setType] = useState('morosidad')
  const [dateFrom, setDateFrom] = useState(monthAgo())
  const [dateTo, setDateTo] = useState(today())
  const [plan, setPlan] = useState('')
  const [gymClass, setGymClass] = useState('')
  const [exportError, setExportError] = useState('')

  const filters = { type, date_from: dateFrom, date_to: dateTo }
  if (type !== 'asistencia' && plan) {
    filters.plan = plan
  }
  if (type === 'asistencia' && gymClass) {
    filters.gym_class = gymClass
  }

  const { data: report, isLoading, isError } = useQuery({
    queryKey: ['report', filters],
    queryFn: () => fetchReport(filters),
  })

  const { data: plans } = useQuery({ queryKey: ['plans'], queryFn: () => fetchPlans() })
  const { data: classes } = useQuery({ queryKey: ['classes'], queryFn: () => fetchClasses() })

  const handleExport = async (format) => {
    try {
      setExportError('')
      await downloadReport({ ...filters, export: format })
    } catch {
      setExportError('No pudimos generar la exportación.')
    }
  }

  return (
    <div>
      <PageHeader
        title="Reportes y auditoría"
        subtitle="Morosidad, facturación y asistencia"
        actions={
          <>
            <Button variant="secondary" onClick={() => handleExport('excel')}>
              Exportar Excel
            </Button>
            <Button onClick={() => handleExport('pdf')}>Exportar PDF</Button>
          </>
        }
      />

      <div className="mb-4 flex gap-2">
        {TYPES.map((option) => (
          <Chip
            key={option.value}
            active={type === option.value}
            onClick={() => setType(option.value)}
          >
            {option.label}
          </Chip>
        ))}
      </div>

      <Card className="mb-6 grid gap-4 md:grid-cols-4">
        <Field label="Desde" htmlFor="date_from">
          <Input
            id="date_from"
            type="date"
            value={dateFrom}
            onChange={(event) => setDateFrom(event.target.value)}
          />
        </Field>
        <Field label="Hasta" htmlFor="date_to">
          <Input
            id="date_to"
            type="date"
            value={dateTo}
            onChange={(event) => setDateTo(event.target.value)}
          />
        </Field>

        {type === 'asistencia' ? (
          <Field label="Clase" htmlFor="gym_class">
            <Select
              id="gym_class"
              value={gymClass}
              onChange={(event) => setGymClass(event.target.value)}
            >
              <option value="">Todas las clases</option>
              {classes?.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </Select>
          </Field>
        ) : (
          <Field label="Plan" htmlFor="plan">
            <Select id="plan" value={plan} onChange={(event) => setPlan(event.target.value)}>
              <option value="">Todos los planes</option>
              {plans?.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </Select>
          </Field>
        )}
      </Card>

      {exportError && (
        <p role="alert" className="mb-4 text-sm text-red-400">
          {exportError}
        </p>
      )}

      {isLoading && <p className="text-gray-500">Generando reporte...</p>}
      {isError && (
        <p role="alert" className="text-red-400">
          No pudimos generar el reporte.
        </p>
      )}

      {report && (
        <>
          <div className="mb-6 grid gap-4 md:grid-cols-4">
            {Object.entries(report.totals).map(([key, value], index) => (
              <Stat
                key={key}
                label={key.replace(/_/g, ' ')}
                value={value}
                tone={TOTAL_TONES[index % TOTAL_TONES.length]}
              />
            ))}
          </div>

          <Card className="p-0 overflow-x-auto">
            <div className="px-5 py-4 border-b border-white/10">
              <h2 className="font-semibold text-white">{report.title}</h2>
            </div>

            {report.rows.length === 0 ? (
              <p className="px-5 py-6 text-gray-500">Sin resultados para los filtros elegidos.</p>
            ) : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-[11px] uppercase tracking-widest text-gray-500">
                    {report.columns.map((column) => (
                      <th key={column.key} className="px-5 py-3 font-normal">
                        {column.label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {report.rows.map((row, index) => (
                    <tr key={index} className="border-t border-white/5">
                      {report.columns.map((column) => (
                        <td key={column.key} className="px-5 py-3 text-gray-300">
                          {row[column.key] ?? '—'}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </Card>
        </>
      )}
    </div>
  )
}

export default ReportesPage
