/**
 * Fetch a slug-addressed resource and turn an API 404 into a real 404 page
 * (correct status code for search engines), while other failures surface as
 * a retryable error state.
 */
export async function useDetailPage<T>(resource: 'services' | 'projects') {
  const route = useRoute()
  const slug = computed(() => String(route.params.slug))
  const result = await useApi<T>(() => `/${resource}/${encodeURIComponent(slug.value)}/`, {
    key: `${resource}-detail-${slug.value}`,
  })
  const status = (result.error.value as { statusCode?: number } | null)?.statusCode
  if (status === 404) {
    throw createError({ statusCode: 404, statusMessage: 'Not Found', fatal: true })
  }
  return result
}
