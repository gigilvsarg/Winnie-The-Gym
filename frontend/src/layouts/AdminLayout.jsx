import { NavLink, Navigate, Outlet, useNavigate } from 'react-router-dom'
import { useCurrentUser } from '../hooks/useCurrentUser'
import { useAuthStore } from '../stores/authStore'
import { cn } from '../lib/utils'

const SECTIONS = [
  { to: '/admin/planes', label: 'Membresías' },
  { to: '/admin/clases', label: 'Clases' },
  { to: '/admin/reportes', label: 'Reportes' },
]

function AdminLayout() {
  const navigate = useNavigate()
  const logout = useAuthStore((state) => state.logout)
  const token = useAuthStore((state) => state.token)
  const { data: user, isLoading, isError } = useCurrentUser()

  if (!token) {
    return <Navigate to="/login" replace />
  }

  if (isLoading) {
    return <p className="p-8 text-gray-500">Cargando backoffice...</p>
  }

  if (isError) {
    return (
      <p className="p-8 text-red-400" role="alert">
        No pudimos validar tu sesión. Volvé a ingresar.
      </p>
    )
  }

  if (user.role !== 'admin') {
    return (
      <p className="p-8 text-red-400" role="alert">
        Solo un administrador puede acceder al backoffice.
      </p>
    )
  }

  return (
    <div className="min-h-screen bg-ink-900 flex">
      <aside className="w-56 shrink-0 bg-ink-800 border-r border-white/10 flex flex-col">
        <div className="flex items-center gap-2 px-5 py-6">
          <span className="h-7 w-7 rounded-full bg-brand" aria-hidden="true" />
          <span className="font-bold text-white">Winnie.</span>
        </div>

        <nav className="flex flex-col gap-1 px-3">
          {SECTIONS.map((section) => (
            <NavLink
              key={section.to}
              to={section.to}
              className={({ isActive }) =>
                cn(
                  'rounded-lg px-3 py-2 text-sm transition-colors',
                  isActive
                    ? 'bg-brand-soft text-brand font-medium'
                    : 'text-gray-400 hover:text-white',
                )
              }
            >
              {section.label}
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto border-t border-white/10 px-5 py-4">
          <p className="text-sm text-white truncate">{user.email}</p>
          <p className="text-xs text-gray-500">Administrador</p>
          <button
            type="button"
            className="mt-2 text-xs text-gray-400 underline hover:text-white"
            onClick={() => {
              logout()
              navigate('/login')
            }}
          >
            Salir
          </button>
        </div>
      </aside>

      <main className="flex-1 p-8 overflow-x-auto">
        <Outlet />
      </main>
    </div>
  )
}

export default AdminLayout
