import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import { z } from 'zod'
import { Button, Card, Field, Input } from '../components/ui'
import { login } from '../services/admin'
import { useAuthStore } from '../stores/authStore'

const schema = z.object({
  email: z.string().email('Ingresá un email válido'),
  password: z.string().min(1, 'Ingresá tu contraseña'),
})

function LoginPage() {
  const navigate = useNavigate()
  const setToken = useAuthStore((state) => state.login)
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({ resolver: zodResolver(schema), defaultValues: { email: '', password: '' } })

  const mutation = useMutation({
    mutationFn: login,
    onSuccess: (data) => {
      setToken(data.access, data.refresh)
      navigate('/admin/planes')
    },
  })

  return (
    <div className="min-h-screen flex items-center justify-center bg-ink-900 p-4">
      <Card className="w-full max-w-sm p-6">
        <div className="flex items-center gap-2 mb-6">
          <span className="h-7 w-7 rounded-full bg-brand" aria-hidden="true" />
          <span className="font-bold text-white">Winnie.</span>
        </div>

        <h1 className="text-xl font-bold text-white mb-1">Backoffice</h1>
        <p className="text-sm text-gray-500 mb-6">Ingresá con tu cuenta de administrador</p>

        <form
          onSubmit={handleSubmit((values) => mutation.mutate(values))}
          className="space-y-4"
          noValidate
        >
          <Field label="Email" htmlFor="email" error={errors.email?.message}>
            <Input id="email" type="email" autoComplete="username" {...register('email')} />
          </Field>

          <Field label="Contraseña" htmlFor="password" error={errors.password?.message}>
            <Input
              id="password"
              type="password"
              autoComplete="current-password"
              {...register('password')}
            />
          </Field>

          {mutation.isError && (
            <p role="alert" className="text-sm text-red-400">
              No pudimos iniciar sesión. Revisá tus credenciales.
            </p>
          )}

          <Button type="submit" className="w-full" disabled={mutation.isPending}>
            {mutation.isPending ? 'Ingresando...' : 'Ingresar'}
          </Button>
        </form>
      </Card>
    </div>
  )
}

export default LoginPage
