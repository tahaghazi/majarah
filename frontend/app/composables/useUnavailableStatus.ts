/**
 * When the content API fails during SSR, answer with 503 instead of 200 so
 * search engines retry later rather than indexing an error state.
 */
export function useUnavailableStatus(error: Ref<unknown>) {
  if (import.meta.server && error.value) {
    const status = (error.value as { statusCode?: number })?.statusCode
    if (status !== 404) setResponseStatus(useRequestEvent()!, 503, 'Service Unavailable')
  }
}
