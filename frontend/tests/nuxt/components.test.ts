import { describe, expect, it } from 'vitest'
import { mountSuspended } from '@nuxt/test-utils/runtime'
import StatItem from '~/components/ui/StatItem.vue'
import ProjectCard from '~/components/project/ProjectCard.vue'
import ServiceCard from '~/components/service/ServiceCard.vue'
import Breadcrumbs from '~/components/ui/Breadcrumbs.vue'
import ErrorState from '~/components/ui/ErrorState.vue'
import EmptyState from '~/components/ui/EmptyState.vue'
import BrandIcon from '~/components/ui/BrandIcon.vue'
import MediaImage from '~/components/ui/MediaImage.vue'
import type { ProjectSummary, ServiceSummary, Statistic } from '~/types/api'

const stat = (over: Partial<Statistic> = {}): Statistic => ({
  id: 1,
  value: 120,
  prefix: '',
  suffix: '+',
  label: 'Projects completed',
  is_placeholder: false,
  ...over,
})

const project = (over: Partial<ProjectSummary> = {}): ProjectSummary => ({
  id: 1,
  slug: 'riyadh-tower',
  title: 'Riyadh Tower',
  summary: 'A summary',
  category: { slug: 'commercial', title: 'Commercial' },
  location: 'Riyadh',
  status: 'completed',
  year: 2024,
  cover_image: { url: 'http://localhost:8000/media/a.jpg', width: 1600, height: 1000, alt: 'Tower facade' },
  featured: true,
  is_placeholder: false,
  ...over,
})

const service: ServiceSummary = {
  id: 1,
  slug: 'general-contracting',
  title: 'General Contracting',
  short_description: 'End-to-end delivery.',
  icon: 'building',
  cover_image: null,
  highlights: ['Foundations', 'Structure', 'Handover'],
  featured: true,
  is_placeholder: false,
}

describe('StatItem', () => {
  it('shows the verified figure with prefix/suffix', async () => {
    const w = await mountSuspended(StatItem, { props: { stat: stat() } })
    expect(w.text()).toContain('120+')
    expect(w.text()).toContain('Projects completed')
  })

  it('shows demo figures without a public placeholder marker', async () => {
    const w = await mountSuspended(StatItem, { props: { stat: stat({ value: 96, suffix: '%', is_placeholder: true }) } })
    expect(w.text()).toContain('96%')
    // Markers only appear for reviewers (?review in the URL)
    expect(w.text()).not.toMatch(/محتوى مؤقت|Placeholder/)
  })
})

describe('ProjectCard', () => {
  it('links to the localised project page and shows facts', async () => {
    const w = await mountSuspended(ProjectCard, { props: { project: project() } })
    const link = w.find('a')
    expect(link.attributes('href')).toMatch(/\/projects\/riyadh-tower$/)
    expect(w.text()).toContain('Commercial')
    expect(w.text()).toContain('Riyadh')
    expect(w.find('img').attributes('alt')).toBe('Tower facade')
  })

  it('falls back to the brand artwork when the image is missing', async () => {
    const w = await mountSuspended(ProjectCard, { props: { project: project({ cover_image: null }) } })
    expect(w.find('img').exists()).toBe(false)
    expect(w.find('svg.brand-lines').exists()).toBe(true)
    expect(w.find('h3').text()).toBe('Riyadh Tower')
  })

  it('labels projects that are not completed', async () => {
    const w = await mountSuspended(ProjectCard, { props: { project: project({ status: 'in_progress' }) } })
    expect(w.text()).toMatch(/قيد التنفيذ|In progress/)
  })
})

describe('ServiceCard', () => {
  it('renders the title as a link with the requested heading level', async () => {
    const w = await mountSuspended(ServiceCard, { props: { service, headingLevel: 'h2' } })
    expect(w.find('h2 a').attributes('href')).toMatch(/\/services\/general-contracting$/)
    expect(w.text()).toContain('End-to-end delivery.')
  })
})

describe('Breadcrumbs', () => {
  it('starts at home and marks the last crumb as the current page', async () => {
    const w = await mountSuspended(Breadcrumbs, {
      props: { items: [{ label: 'Projects', to: '/projects' }, { label: 'Riyadh Tower' }] },
    })
    const items = w.findAll('li')
    expect(items).toHaveLength(3)
    expect(w.find('[aria-current="page"]').text()).toBe('Riyadh Tower')
    expect(w.find('nav').attributes('aria-label')).toBeTruthy()
  })
})

describe('State components', () => {
  it('ErrorState is announced and offers a retry', async () => {
    const w = await mountSuspended(ErrorState)
    expect(w.find('[role="alert"]').exists()).toBe(true)
    await w.find('button').trigger('click')
    expect(w.emitted('retry')).toHaveLength(1)
  })

  it('EmptyState shows the provided message', async () => {
    const w = await mountSuspended(EmptyState, { props: { text: 'Nothing here yet' } })
    expect(w.text()).toContain('Nothing here yet')
  })
})

describe('BrandIcon', () => {
  it('is decorative and falls back for unknown names', async () => {
    const w = await mountSuspended(BrandIcon, { props: { name: 'does-not-exist' } })
    expect(w.find('svg').attributes('aria-hidden')).toBe('true')
    expect(w.find('path').attributes('d')).toBeTruthy()
  })
})

describe('MediaImage', () => {
  const image = {
    url: 'http://cdn.test/a.jpg',
    width: 1600,
    height: 1000,
    alt: 'Facade',
    srcset: [
      { url: 'http://cdn.test/a__w480.webp', width: 480 },
      { url: 'http://cdn.test/a__w960.webp', width: 960 },
      { url: 'http://cdn.test/a__w1440.webp', width: 1440 },
      { url: 'http://cdn.test/a.jpg', width: 1600 },
    ],
  }

  it('renders responsive sources with intrinsic size and lazy loading', async () => {
    const w = await mountSuspended(MediaImage, { props: { image, sizes: '50vw' } })
    const img = w.find('img')
    expect(img.attributes('srcset')).toContain('a__w480.webp 480w')
    expect(img.attributes('sizes')).toBe('50vw')
    expect(img.attributes('src')).toBe('http://cdn.test/a__w1440.webp')
    expect(img.attributes('width')).toBe('1600')
    expect(img.attributes('loading')).toBe('lazy')
    expect(img.attributes('alt')).toBe('Facade')
  })

  it('falls back to the original when no renditions exist', async () => {
    const w = await mountSuspended(MediaImage, { props: { image: { ...image, srcset: [] }, eager: true } })
    const img = w.find('img')
    expect(img.attributes('src')).toBe('http://cdn.test/a.jpg')
    expect(img.attributes('srcset')).toBeUndefined()
    expect(img.attributes('loading')).toBe('eager')
  })
})
