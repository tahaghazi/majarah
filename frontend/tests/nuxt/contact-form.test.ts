import { beforeEach, describe, expect, it, vi } from 'vitest'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { flushPromises } from '@vue/test-utils'
import ContactForm from '~/components/contact/ContactForm.vue'

const { apiFetchMock, mode } = vi.hoisted(() => ({ apiFetchMock: vi.fn(), mode: { static: false } }))
mockNuxtImport('apiFetch', () => apiFetchMock)
mockNuxtImport('useStaticData', () => () => mode.static)

async function fillValid(w: Awaited<ReturnType<typeof mountSuspended>>) {
  await w.find('#f-name').setValue('Sara Ahmed')
  await w.find('#f-phone').setValue('+966 50 000 0000')
  await w.find('#f-message').setValue('We need a quote for a villa.')
}

describe('ContactForm', () => {
  beforeEach(() => {
    mode.static = false
    useRuntimeConfig().public.formEndpoint = ''
    vi.unstubAllGlobals()
    apiFetchMock.mockReset()
    apiFetchMock.mockImplementation(async (path: string) => (path === '/contact/token/' ? { token: 'signed' } : {}))
  })

  it('shows field errors and does not call the API when invalid', async () => {
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('[role="alert"]').exists()).toBe(true)
    expect(w.find('#f-name').attributes('aria-invalid')).toBe('true')
    expect(w.find('#f-phone').attributes('aria-invalid')).toBe('true')
    expect(w.find('#f-message').attributes('aria-invalid')).toBe('true')
    expect(apiFetchMock).not.toHaveBeenCalledWith('/contact/', expect.anything())
  })

  it('shows success only after the API accepts the request', async () => {
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()

    const post = apiFetchMock.mock.calls.find(([path]) => path === '/contact/')
    expect(post).toBeDefined()
    const body = post![1].body as FormData
    expect(body.get('name')).toBe('Sara Ahmed')
    expect(body.get('token')).toBe('signed')
    expect(body.get('website')).toBeNull() // empty honeypot is not sent
    expect(w.find('[role="status"] h2').exists()).toBe(true)
    expect(w.find('form').exists()).toBe(false)
  })

  it('maps server field errors back onto the form instead of faking success', async () => {
    apiFetchMock.mockImplementation(async (path: string) => {
      if (path === '/contact/token/') return { token: 'signed' }
      throw {
        data: {
          error: { status: 400, code: 'validation_error', message: 'Please correct the highlighted fields.', fields: { phone: ['Enter a valid phone number.'] } },
        },
      }
    })
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('[role="status"]').exists()).toBe(false)
    expect(w.find('#f-phone').attributes('aria-invalid')).toBe('true')
    expect(w.text()).toContain('Enter a valid phone number.')
  })

  it('explains network failures', async () => {
    apiFetchMock.mockImplementation(async (path: string) => {
      if (path === '/contact/token/') return { token: 'signed' }
      throw new Error('fetch failed')
    })
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('[role="alert"]').text()).toMatch(/الاتصال بالخادم|reach the server/)
    expect(w.find('form').exists()).toBe(true)
  })

  it('handles rate limiting with a clear message', async () => {
    apiFetchMock.mockImplementation(async (path: string) => {
      if (path === '/contact/token/') return { token: 'signed' }
      throw { data: { error: { status: 429, code: 'throttled', message: '' } } }
    })
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('[role="alert"]').text()).toMatch(/عدداً كبيراً|Too many requests/)
  })

  it('posts to Netlify Forms in static data mode, without calling the API', async () => {
    mode.static = true
    const fetchMock = vi.fn(async () => new Response('', { status: 200 }))
    vi.stubGlobal('fetch', fetchMock)
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()

    expect(apiFetchMock).not.toHaveBeenCalled()
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit]
    expect(url).toBe('/')
    const body = init.body as FormData
    expect(body.get('form-name')).toBe('enquiry')
    expect(body.get('name')).toBe('Sara Ahmed')
    expect(w.find('[role="status"] h2').exists()).toBe(true)
  })

  it('shows an error, not success, when the Netlify submission fails', async () => {
    mode.static = true
    vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 404 })))
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('[role="alert"]').exists()).toBe(true)
    expect(w.find('form').exists()).toBe(true)
  })

  it('posts to the configured form service with its conventions when an endpoint is set', async () => {
    mode.static = true
    useRuntimeConfig().public.formEndpoint = 'https://formsubmit.co/ajax/team@example.com'
    const fetchMock = vi.fn(async () => Response.json({ success: 'true' }))
    vi.stubGlobal('fetch', fetchMock)
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()

    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit]
    expect(url).toBe('https://formsubmit.co/ajax/team@example.com')
    const body = init.body as FormData
    expect(body.get('form-name')).toBeNull()
    expect(body.get('_subject')).toBe('Website enquiry: Sara Ahmed')
    expect(body.get('_honey')).toBe('')
    expect(w.find('[role="status"] h2').exists()).toBe(true)
  })

  it('does not show success when the form service rejects the submission', async () => {
    mode.static = true
    useRuntimeConfig().public.formEndpoint = 'https://formsubmit.co/ajax/team@example.com'
    vi.stubGlobal('fetch', vi.fn(async () => Response.json({ success: 'false', message: 'needs activation' })))
    const w = await mountSuspended(ContactForm)
    await flushPromises()
    await fillValid(w)
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(w.find('[role="alert"]').exists()).toBe(true)
  })
})
