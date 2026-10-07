import type { NitroFetchOptions } from 'nitropack'
import type { ApiErrorBody } from '~/types/api'

/**
 * Base URL for API calls. During SSR the server may use a private, internal
 * address (NUXT_API_INTERNAL_BASE); the browser always uses the public one.
 */
export function useApiBase(): string {
  const config = useRuntimeConfig()
  if (import.meta.server && config.apiInternalBase) return config.apiInternalBase as string
  return config.public.apiBase as string
}

/**
 * Cached, SSR-friendly GET against the Django content API.
 * The active locale is sent as ?lang= so responses are cacheable per URL.
 */
export function useApi<T>(
  path: string | (() => string),
  options: { query?: MaybeRefOrGetter<Record<string, unknown>>; key?: string; lazy?: boolean } = {},
) {
  const { locale } = useI18n()
  const base = useApiBase()
  const resolvedPath = () => (typeof path === 'function' ? path() : path)
  const query = computed(() => ({ ...(toValue(options.query) || {}), lang: locale.value }))
  const key = computed(() => `${options.key || resolvedPath()}:${JSON.stringify(query.value)}`)

  return useAsyncData<T>(
    key,
    () => $fetch<T>(resolvedPath(), { baseURL: base, query: query.value, retry: 1, timeout: 10000 }),
    { lazy: options.lazy, dedupe: 'defer' },
  )
}

/** Imperative request (form submissions) with the same base URL and locale. */
export function apiFetch<T>(path: string, options: NitroFetchOptions<string> = {}) {
  const base = useApiBase()
  const lang = useNuxtApp().$i18n.locale.value
  return $fetch<T>(path, { baseURL: base, ...options, query: { ...(options.query || {}), lang } } as any)
}

/** Normalise an error thrown by $fetch into the API's error envelope. */
export function toApiError(err: unknown): ApiErrorBody['error'] {
  const data = (err as { data?: ApiErrorBody })?.data
  if (data?.error) return data.error
  const status = (err as { statusCode?: number; status?: number })?.statusCode ?? 0
  return { status, code: status ? 'http_error' : 'network_error', message: '' }
}
