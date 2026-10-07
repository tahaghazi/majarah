import type { SitePayload } from '~/types/api'

/**
 * Site-wide data (company, settings, navigation, page SEO), fetched once per
 * locale in app.vue and shared everywhere through Nuxt's async-data cache.
 * Components read it with `useSite()`; it is null if the API is unreachable,
 * and every consumer must degrade gracefully in that case.
 */
export function useSiteData() {
  return useApi<SitePayload>('/site/', { key: 'site' })
}

export function useSite() {
  const { locale } = useI18n()
  const nuxtApp = useNuxtApp()
  return computed<SitePayload | null>(() => {
    const key = `site:${JSON.stringify({ lang: locale.value })}`
    return (nuxtApp.payload.data[key] as SitePayload | undefined) ?? null
  })
}

/**
 * Should placeholder-flagged items show their "placeholder" marker?
 * Markers are off by default so the demo site reads as finished. Reviewers add
 * `?review` to any URL to see which content still needs replacing.
 */
export function usePlaceholderPreview() {
  const site = useSite()
  const route = useRoute()
  return computed(() => (site.value?.settings.preview_placeholders ?? false) && 'review' in route.query)
}
