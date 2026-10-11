/**
 * File name of a saved API response in the static content snapshot
 * (frontend/data/), shared by the snapshot script and the site's data loader.
 *
 *   ('/projects/', { lang: 'en', page: 2, page_size: 12 }) -> /data/projects/page.2--page_size.12.en.json
 *   ('/services/concrete/', { lang: 'ar' })                -> /data/services/concrete/ar.json
 */
export function snapshotFile(path: string, query: Record<string, unknown> = {}): string {
  const lang = String(query.lang ?? 'ar')
  const params = Object.keys(query)
    .filter((k) => k !== 'lang' && query[k] !== undefined && query[k] !== null && query[k] !== '')
    .sort()
    .map((k) => `${k}.${String(query[k])}`)
  const dir = decodeURIComponent(path).replace(/^\/+|\/+$/g, '')
  return `/data/${dir}/${params.length ? `${params.join('--')}.` : ''}${lang}.json`
}
