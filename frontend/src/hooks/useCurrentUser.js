import { useQuery } from '@tanstack/react-query'
import { fetchCurrentUser } from '../services/admin'
import { useAuthStore } from '../stores/authStore'

export function useCurrentUser() {
  const token = useAuthStore((state) => state.token)

  return useQuery({
    queryKey: ['current-user', token],
    queryFn: fetchCurrentUser,
    enabled: Boolean(token),
    retry: false,
  })
}
