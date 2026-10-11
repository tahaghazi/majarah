import { beforeEach, describe, expect, it, vi } from 'vitest'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { flushPromises } from '@vue/test-utils'
import QuickQuote from '~/components/contact/QuickQuote.vue'
import CountUp from '~/components/ui/CountUp.vue'
import StatementReveal from '~/components/home/StatementReveal.vue'
import BrandLogo from '~/components/layout/BrandLogo.vue'
import HomeProcess from '~/components/home/HomeProcess.vue'

const { apiFetchMock } = vi.hoisted(() => ({ apiFetchMock: vi.fn() }))
mockNuxtImport('apiFetch', () => apiFetchMock)
// These tests cover the API path; static (Netlify) mode is covered in contact-form.test.ts.
mockNuxtImport('useStaticData', () => () => false)

describe('QuickQuote', () => {
  beforeEach(() => {
    apiFetchMock.mockReset()
    apiFetchMock.mockImplementation(async (path: string) => (path === '/contact/token/' ? { token: 'signed' } : {}))
  })

  it('requires only name and phone, and never shows success on validation errors', async () => {
    const w = await mountSuspended(QuickQuote)
    await flushPromises()
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('#q-name').attributes('aria-invalid')).toBe('true')
    expect(w.find('#q-phone').attributes('aria-invalid')).toBe('true')
    expect(w.find('[role="status"]').exists()).toBe(false)
    expect(apiFetchMock).not.toHaveBeenCalledWith('/contact/', expect.anything())
  })

  it('sends a quote request without a message and confirms after the API accepts it', async () => {
    const w = await mountSuspended(QuickQuote)
    await flushPromises()
    await w.find('#q-name').setValue('Sara Ahmed')
    await w.find('#q-phone').setValue('+966 50 000 0000')
    await w.find('form').trigger('submit')
    await flushPromises()
    const post = apiFetchMock.mock.calls.find(([p]) => p === '/contact/')
    const body = post![1].body as FormData
    expect(body.get('kind')).toBe('quote')
    expect(body.get('message')).toBeNull()
    expect(w.find('[role="status"] h3').exists()).toBe(true)
  })
})

describe('CountUp', () => {
  it('renders the final value on the server and without motion', async () => {
    const w = await mountSuspended(CountUp, { props: { value: 1250 } })
    expect(w.text()).toMatch(/1.?250/)
  })
})

describe('StatementReveal', () => {
  it('keeps every word as real text in reading order', async () => {
    const w = await mountSuspended(StatementReveal, { props: { text: 'Every building begins as a line' } })
    const words = w.findAll('.statement-word').map((s) => s.text())
    expect(words).toEqual(['Every', 'building', 'begins', 'as', 'a', 'line'])
    expect(w.find('h2').exists()).toBe(true)
  })
})

describe('BrandLogo', () => {
  it('uses the reversed vector artwork on dark backgrounds', async () => {
    const w = await mountSuspended(BrandLogo, { props: { tone: 'dark' } })
    const srcs = w.findAll('img').map((i) => i.attributes('src'))
    expect(srcs).toContain('/brand/logo-mark-reversed.svg')
    expect(srcs).toContain('/brand/logo-wordmark-reversed.svg')
    expect(w.find('img.brand-wordmark').attributes('alt')).toBeTruthy()
  })

  it('inlines the mark (with animatable layers) only when the entrance is requested', async () => {
    const w = await mountSuspended(BrandLogo, { props: { tone: 'dark', animate: true } })
    expect(w.find('#mj-navy').exists()).toBe(true)
    expect(w.find('#mj-gold').exists()).toBe(true)
    expect(w.find('.brand-mark').attributes('aria-hidden')).toBe('true')
  })

  it('uses the original colours on light backgrounds', async () => {
    const w = await mountSuspended(BrandLogo, { props: { tone: 'light', link: false } })
    expect(w.find('img').attributes('src')).toBe('/brand/logo-mark.svg')
  })
})

describe('HomeProcess', () => {
  const steps = ['Consultation', 'Planning', 'Delivery'].map((title, i) => ({
    id: i + 1,
    title,
    description: '',
    is_placeholder: false,
  }))

  it('is an ordered list of exactly the steps, with the decorative line outside it', async () => {
    const w = await mountSuspended(HomeProcess, { props: { steps } })
    expect(w.findAll('ol > li')).toHaveLength(3)
    expect(w.find('.track').attributes('aria-hidden')).toBe('true')
    expect(w.findAll('.step.is-lit')).toHaveLength(3) // fully drawn before scroll logic runs
  })
})
