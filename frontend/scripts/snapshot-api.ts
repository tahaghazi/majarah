/**
 * Save the Django API's content into the frontend so the site runs without a
 * backend (static data mode). Writes data/** (one JSON file per API
 * response and language) and copies every referenced image into public/media/.
 *
 *   # with Django running on :8000
 *   node --experimental-strip-types scripts/snapshot-api.ts
 *
 * Options via env: API_BASE (default http://127.0.0.1:8000/api/v1),
 * MEDIA_ROOT (default ../backend/media), PAGE_SIZE (default 12, must match pages/projects).
 */
import { cpSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { snapshotFile } from '../shared/snapshot.ts'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const API = (process.env.API_BASE || 'http://127.0.0.1:8000/api/v1').replace(/\/$/, '')
const MEDIA_ROOT = resolve(ROOT, process.env.MEDIA_ROOT || '../backend/media')
const PAGE_SIZE = Number(process.env.PAGE_SIZE || 12)
const LANGS = ['ar', 'en']
const OUT_DATA = join(ROOT, 'data')
const OUT_MEDIA = join(ROOT, 'public', 'media')

// Absolute media URLs (http://host/media/...) become site-relative (/media/...).
const MEDIA_URL = /https?:\/\/[^"\s,]+?(\/media\/[^"\s,]+)/g
const mediaFiles = new Set<string>()
let files = 0

async function save(path: string, query: Record<string, unknown>) {
  const url = new URL(API + path)
  for (const [k, v] of Object.entries(query)) if (v !== undefined && v !== '') url.searchParams.set(k, String(v))
  const res = await fetch(url)
  if (!res.ok) throw new Error(`${res.status} ${url}`)
  const text = (await res.text()).replace(MEDIA_URL, (_m, p: string) => {
    mediaFiles.add(decodeURIComponent(p.slice('/media/'.length)))
    return p
  })
  const file = join(ROOT, snapshotFile(path, query))
  mkdirSync(dirname(file), { recursive: true })
  writeFileSync(file, text)
  files++
  return JSON.parse(text)
}

rmSync(OUT_DATA, { recursive: true, force: true })
rmSync(OUT_MEDIA, { recursive: true, force: true })

for (const lang of LANGS) {
  for (const path of ['/site/', '/pages/home/', '/company/', '/project-categories/', '/sitemap/']) await save(path, { lang })

  const services = await save('/services/', { lang })
  for (const s of services) await save(`/services/${s.slug}/`, { lang })

  const categories: { slug: string }[] = await save('/project-categories/', { lang })
  const projectSlugs = new Set<string>()
  for (const category of [undefined, ...categories.map((c) => c.slug)]) {
    for (let page = 1; ; page++) {
      const data = await save('/projects/', { lang, category, page, page_size: PAGE_SIZE })
      for (const p of data.results) projectSlugs.add(p.slug)
      if (!data.next) break
    }
  }
  for (const slug of projectSlugs) await save(`/projects/${slug}/`, { lang })
}

for (const rel of mediaFiles) {
  const dest = join(OUT_MEDIA, rel)
  mkdirSync(dirname(dest), { recursive: true })
  cpSync(join(MEDIA_ROOT, rel), dest)
}

console.log(`Saved ${files} API responses to data/ and ${mediaFiles.size} images to public/media.`)
