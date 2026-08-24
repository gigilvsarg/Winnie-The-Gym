import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import {
  Badge,
  Button,
  Card,
  Field,
  Input,
  PageHeader,
  Textarea,
} from '../../components/ui'
import { apiErrorMessage } from '../../lib/utils'
import { createPlan, deletePlan, fetchPlans, updatePlan } from '../../services/admin'

const schema = z.object({
  name: z.string().min(1, 'El nombre es obligatorio'),
  description: z.string().optional(),
  price: z.coerce.number().positive('El precio debe ser mayor a 0'),
  duration_days: z.coerce.number().int().positive('La duración debe ser mayor a 0'),
  weekly_class_credits: z.coerce.number().int().min(0, 'No puede ser negativo'),
})

const EMPTY_PLAN = {
  name: '',
  description: '',
  price: '',
  duration_days: 30,
  weekly_class_credits: 0,
}

const currency = (value) =>
  `$ ${Number(value).toLocaleString('es-AR', { maximumFractionDigits: 0 })}`

function PlanForm({ plan, onClose }) {
  const queryClient = useQueryClient()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: plan
      ? {
          name: plan.name,
          description: plan.description ?? '',
          price: plan.price,
          duration_days: plan.duration_days,
          weekly_class_credits: plan.weekly_class_credits,
        }
      : EMPTY_PLAN,
  })

  const mutation = useMutation({
    mutationFn: (values) => (plan ? updatePlan(plan.id, values) : createPlan(values)),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plans'] })
      onClose()
    },
  })

  return (
    <Card className="mb-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="font-semibold text-white">
          {plan ? `Editar plan · ${plan.name}` : 'Nuevo plan'}
        </h2>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={onClose}>
            Cancelar
          </Button>
          <Button form="plan-form" type="submit" disabled={mutation.isPending}>
            Guardar
          </Button>
        </div>
      </div>

      <form
        id="plan-form"
        onSubmit={handleSubmit((values) => mutation.mutate(values))}
        className="grid gap-4 md:grid-cols-2"
        noValidate
      >
        <Field label="Nombre del plan" htmlFor="name" error={errors.name?.message}>
          <Input id="name" {...register('name')} />
        </Field>

        <Field label="Precio" htmlFor="price" error={errors.price?.message}>
          <Input id="price" type="number" step="0.01" {...register('price')} />
        </Field>

        <Field
          label="Duración (días)"
          htmlFor="duration_days"
          error={errors.duration_days?.message}
        >
          <Input id="duration_days" type="number" {...register('duration_days')} />
        </Field>

        <Field
          label="Clases por semana"
          htmlFor="weekly_class_credits"
          error={errors.weekly_class_credits?.message}
        >
          <Input id="weekly_class_credits" type="number" {...register('weekly_class_credits')} />
        </Field>

        <div className="md:col-span-2">
          <Field label="Descripción corta" htmlFor="description">
            <Textarea id="description" {...register('description')} />
          </Field>
        </div>

        {mutation.isError && (
          <p role="alert" className="md:col-span-2 text-sm text-red-400">
            {apiErrorMessage(
              mutation.error,
              'No pudimos guardar el plan. Revisá los datos e intentá de nuevo.',
            )}
          </p>
        )}
      </form>
    </Card>
  )
}

function PlanCard({ plan, onEdit, onArchive, onDelete }) {
  return (
    <Card accent={plan.is_active} className="flex flex-col">
      <div className="flex items-start justify-between gap-2">
        <div>
          <h3 className="text-lg font-bold text-white">{plan.name}</h3>
          <p className="text-sm text-gray-500">{plan.description}</p>
        </div>
        <Badge tone={plan.is_active ? 'brand' : 'neutral'}>
          {plan.active_subscriptions} socios
        </Badge>
      </div>

      <p className="mt-4 font-mono text-3xl font-semibold text-brand">
        {currency(plan.price)}
        <span className="ml-1 text-sm text-gray-500">/{plan.duration_days}d</span>
      </p>
      <p className="text-xs text-gray-500 mt-1">
        {currency(plan.monthly_price)} por mes · {plan.weekly_class_credits} clases/semana
      </p>

      {!plan.is_active && (
        <p className="mt-3">
          <Badge tone="warning">Archivado</Badge>
        </p>
      )}

      <div className="mt-5 flex gap-2">
        <Button variant="secondary" onClick={() => onEdit(plan)}>
          Editar
        </Button>
        {plan.is_active && (
          <Button variant="secondary" onClick={() => onArchive(plan)}>
            Archivar
          </Button>
        )}
        <Button variant="danger" onClick={() => onDelete(plan)}>
          Borrar
        </Button>
      </div>
    </Card>
  )
}

function PlanesPage() {
  const queryClient = useQueryClient()
  const [formState, setFormState] = useState(null)
  const [actionError, setActionError] = useState('')
  const { data: plans, isLoading, isError } = useQuery({ queryKey: ['plans'], queryFn: () => fetchPlans() })

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ['plans'] })

  const archiveMutation = useMutation({
    mutationFn: (plan) => updatePlan(plan.id, { is_active: false }),
    onSuccess: invalidate,
  })

  const deleteMutation = useMutation({
    mutationFn: (plan) => deletePlan(plan.id),
    onSuccess: () => {
      setActionError('')
      invalidate()
    },
    onError: (error) =>
      setActionError(
        apiErrorMessage(error, 'No pudimos borrar el plan: puede tener suscripciones asociadas.'),
      ),
  })

  const activeCount = plans ? plans.filter((plan) => plan.is_active).length : 0
  const totalMembers = plans
    ? plans.reduce((total, plan) => total + plan.active_subscriptions, 0)
    : 0

  return (
    <div>
      <PageHeader
        title="Planes de membresía"
        subtitle={`${activeCount} planes activos · ${totalMembers.toLocaleString('es-AR')} socios`}
        actions={
          <Button onClick={() => setFormState({ plan: null })}>+ Nuevo plan</Button>
        }
      />

      {formState && (
        <PlanForm plan={formState.plan} onClose={() => setFormState(null)} />
      )}

      {actionError && (
        <p role="alert" className="mb-4 text-sm text-red-400">
          {actionError}
        </p>
      )}

      {isLoading && <p className="text-gray-500">Cargando planes...</p>}
      {isError && (
        <p role="alert" className="text-red-400">
          No pudimos cargar los planes.
        </p>
      )}

      {plans && plans.length === 0 && (
        <p className="text-gray-500">Todavía no hay planes cargados.</p>
      )}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {plans?.map((plan) => (
          <PlanCard
            key={plan.id}
            plan={plan}
            onEdit={(selected) => setFormState({ plan: selected })}
            onArchive={(selected) => archiveMutation.mutate(selected)}
            onDelete={(selected) => deleteMutation.mutate(selected)}
          />
        ))}
      </div>
    </div>
  )
}

export default PlanesPage
