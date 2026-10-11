import { describe, expect, it } from 'vitest'
import { snapshotFile } from '../../shared/snapshot'

describe('snapshotFile', () => {
  it('names list responses by sorted query, without lang or empty values', () => {
    expect(snapshotFile('/projects/', { lang: 'en', page_size: 12, page: 2, category: undefined })).toBe(
      '/data/projects/page.2--page_size.12.en.json',
    )
    expect(snapshotFile('/projects/', { lang: 'ar', category: 'residential', page: 1, page_size: 12 })).toBe(
      '/data/projects/category.residential--page.1--page_size.12.ar.json',
    )
  })

  it('names detail responses by decoded path and language', () => {
    expect(snapshotFile('/services/mep-works/', { lang: 'ar' })).toBe('/data/services/mep-works/ar.json')
    expect(snapshotFile('/projects/%D9%85%D8%B4%D8%B1%D9%88%D8%B9/', { lang: 'en' })).toBe('/data/projects/مشروع/en.json')
  })

  it('defaults to Arabic', () => {
    expect(snapshotFile('/site/')).toBe('/data/site/ar.json')
  })
})
