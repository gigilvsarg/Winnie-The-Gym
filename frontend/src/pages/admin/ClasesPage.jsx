import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import {
  Badge,
  Button,
  Card,
  Chip,
  Field,
  Input,
  PageHeader,
  Select,
  Textarea,
} from '../../components/ui'
import { apiErrorMessage } from '../../lib/utils'
import { createClass, deleteClass, fetchClasses, updateClass } from '../../services/admin'

const WEEKDAYS = [
  { value: 0, label: 'Lunes' },
  { value: 1, label: 'Martes' },
  { value: 2, label: 'Miércoles' },
  { value: 3, label: 'Jueves' },
  { value: 4, label: 'Viernes' },
  { value: 5, label: 'Sábado' },
  { value: 6, label: 'Domingo' },
]

const schema = z
  .object({
    name: z.string().min(1, 'El nombre es obligatorio'),
    description: z.string().optional(),
    instructor: z.string().min(1, 'El instructor es obligatorio'),
    weekday: z.coerce.number().int().min(0).max(6),
    start_time: z.string().min(1, 'Indicá la hora de inicio'),
    end_time: z.string().min(1, 'Indicá la hora de fin'),
    max_capacity: z.coerce.number().int().positive('El cupo debe ser mayor a 0'),
  })
  .refine((values) => values.end_time > values.start_time, {
    path: ['end_time'],
    message: 'La hora de fin debe ser posterior a la de inicio',
  })

const EMPTY_CLASS = {
  name: '',
  description: '',
  instructor: '',
  weekday: 0,
  start_time: '',
  end_time: '',
  max_capacity: 20,
}

function ClassForm({ gymClass, onClose }) {
  const queryClient = useQueryClient()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: gymClass
      ? {
          name: gymClass.name,
          description: gymClass.description ?? '',
          instructor: gymClass.instructor,
          weekday: gymClass.weekday,
          start_time: gymClass.start_time.slice(0, 5),
          end_time: gymClass.end_time.slice(0, 5),
          max_capacity: gymClass.max_capacity,
        }
      : EMPTY_CLASS,
  })

  const mutation = useMutation({
    mutationFn: (values) =>
      gymClass ? updateClass(gymClass.id, values) : createClass(values),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['classes'] })
      onClose()
    },
  })

  return (
    <Card className="mb-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="font-semibold text-white">
          {gymClass ? `Editar clase · ${gymClass.name}` : 'Nueva clase'}
        </h2>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={onClose}>
            Cancelar
          </Button>
          <Button form="class-form" type="submit" disabled={mutation.isPending}>
            Guardar
          </Button>
        </div>
      </div>

      <form
        id="class-form"
        onSubmit={handleSubmit((values) => mutation.mutate(values))}
        className="grid gap-4 md:grid-cols-2"
        noValidate
      >
        <Field label="Nombre" htmlFor="name" error={errors.name?.message}>
          <Input id="name" {...register('name')} />
        </Field>

        <Field label="Instructor" htmlFor="instructor" error={errors.instructor?.message}>
          <Input id="instructor" {...register('instructor')} />
        </Field>

        <Field label="Día" htmlFor="weekday" error={errors.weekday?.message}>
          <Select id="weekday" {...register('weekday')}>
            {WEEKDAYS.map((day) => (
              <option key={day.value} value={day.value}>
                {day.label}
              </option>
            ))}
          </Select>
        </Field>

        <Field label="Cupo máximo" htmlFor="max_capacity" error={errors.max_capacity?.message}>
          <Input id="max_capacity" type="number" {...register('max_capacity')} />
        </Field>

        <Field label="Hora de inicio" htmlFor="start_time" error={errors.start_time?.message}>
          <Input id="start_time" type="time" {...register('start_time')} />
        </Field>

        <Field label="Hora de fin" htmlFor="end_time" error={errors.end_time?.message}>
          <Input id="end_time" type="time" {...register('end_time')} />
        </Field>

        <div className="md:col-span-2">
          <Field label="Descripción" htmlFor="description">
            <Textarea id="description" {...register('description')} />
          </Field>
        </div>

        {mutation.isError && (
          <p role="alert" className="md:col-span-2 text-sm text-red-400">
            {apiErrorMessage(
              mutation.error,
              'No pudimos guardar la clase. Revisá los datos e intentá de nuevo.',
            )}
          </p>
        )}
      </form>
    </Card>
  )
}

function occupancyTone(gymClass) {
  if (gymClass.available_slots === 0) {
    return 'danger'
  }
  return gymClass.available_slots <= gymClass.max_capacity / 4 ? 'warning' : 'success'
}

function ClasesPage() {
  const queryClient = useQueryClient()
  const [formState, setFormState] = useState(null)
  const [weekday, setWeekday] = useState('')
  const [search, setSearch] = useState('')
  const [actionError, setActionError] = useState('')

  const filters = {}
  if (weekday !== '') {
    filters.weekday = weekday
  }
  if (search) {
    filters.search = search
  }

  const {
    data: classes,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ['classes', weekday, search],
    queryFn: () => fetchClasses(filters),
  })

  const deleteMutation = useMutation({
    mutationFn: (gymClass) => deleteClass(gymClass.id),
    onSuccess: () => {
      setActionError('')
      queryClient.invalidateQueries({ queryKey: ['classes'] })
    },
    onError: (error) =>
      setActionError(
        apiErrorMessage(error, 'No pudimos borrar la clase: puede tener reservas vigentes.'),
      ),
  })

  return (
    <div>
      <PageHeader
        title="Clases y horarios"
        subtitle="Creación, edición y cupos máximos de las actividades"
        actions={<Button onClick={() => setFormState({ gymClass: null })}>+ Nueva clase</Button>}
      />

      {formState && (
        <ClassForm gymClass={formState.gymClass} onClose={() => setFormState(null)} />
      )}

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <Chip active={weekday === ''} onClick={() => setWeekday('')}>
          Todas
        </Chip>
        {WEEKDAYS.map((day) => (
          <Chip
            key={day.value}
            active={weekday === String(day.value)}
            onClick={() => setWeekday(String(day.value))}
          >
            {day.label}
          </Chip>
        ))}
        <Input
          aria-label="Buscar clase"
          placeholder="Buscar clase..."
          className="ml-auto w-56"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
      </div>

      {actionError && (
        <p role="alert" className="mb-4 text-sm text-red-400">
          {actionError}
        </p>
      )}

      {isLoading && <p className="text-gray-500">Cargando clases...</p>}
      {isError && (
        <p role="alert" className="text-red-400">
          No pudimos cargar las clases.
        </p>
      )}

      {classes && classes.length === 0 && (
        <p className="text-gray-500">No hay clases para este filtro.</p>
      )}

      <div className="flex flex-col gap-2">
        {classes?.map((gymClass) => (
          <Card key={gymClass.id} className="flex flex-wrap items-center gap-4 py-4">
            <div className="min-w-48">
              <p className="font-semibold text-white">{gymClass.name}</p>
              <p className="text-sm text-gray-500">
                {gymClass.weekday_display} · {gymClass.start_time.slice(0, 5)}-
                {gymClass.end_time.slice(0, 5)}
              </p>
            </div>

            <p className="text-sm text-gray-400 min-w-40">{gymClass.instructor}</p>

            <Badge tone={occupancyTone(gymClass)}>
              {gymClass.booked_slots}/{gymClass.max_capacity} reservados
            </Badge>

            {!gymClass.is_active && <Badge tone="neutral">Inactiva</Badge>}

            <div className="ml-auto flex gap-2">
              <Button
                variant="secondary"
                onClick={() => setFormState({ gymClass })}
              >
                Editar
              </Button>
              <Button variant="danger" onClick={() => deleteMutation.mutate(gymClass)}>
                Borrar
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}

export default ClasesPage
