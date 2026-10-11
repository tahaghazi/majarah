import snapshot from '../../../data/sitemap/ar.json'

/**
 * Dynamic sitemap entries (services and projects) for @nuxtjs/sitemap.
 * Django only returns published, non-placeholder items; in static data mode
 * the saved snapshot of that response is used. Each URL is emitted
 * for every locale via the i18n integration (`_i18nTransform`).
 */
interface SitemapPayload {
  services: { slug: string; lastmod: string }[]
  projects: { slug: string; lastmod: string }[]
}

export default defineSitemapEventHandler(async () => {
  const config = useRuntimeConfig()
  const base = (config.apiInternalBase as string) || (config.public.apiBase as string)
  try {
    const data =
      config.public.dataSource === 'static'
        ? (snapshot as SitemapPayload)
        : await $fetch<SitemapPayload>('/sitemap/', { baseURL: base, timeout: 8000 })
    return [
      ...data.services.map((s) => ({ loc: `/services/${s.slug}`, lastmod: s.lastmod, _i18nTransform: true })),
      ...data.projects.map((p) => ({ loc: `/projects/${p.slug}`, lastmod: p.lastmod, _i18nTransform: true })),
    ]
  } catch (err) {
    console.error('[sitemap] could not load dynamic URLs from the API', err)
    return []
  }
})
