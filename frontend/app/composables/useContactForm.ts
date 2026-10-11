/**
 * Contact form state machine: idle → submitting → success | error.
 * Validation mirrors the Django serializer so users get instant feedback,
 * but the server remains the source of truth (its field errors are mapped
 * back onto the form). Success is only shown after a real 201 from the API.
 *
 * In static data mode there is no API. Submissions go to the form service at
 * NUXT_PUBLIC_FORM_ENDPOINT (e.g. https://formsubmit.co/ajax/<email>, which
 * emails each enquiry), or, when that is unset, to Netlify Forms (declared to
 * Netlify by <NetlifyFormBlueprint>, listed under Forms in the dashboard).
 */
export const NETLIFY_FORM_NAME = 'enquiry'
export type FormStatus = 'idle' | 'submitting' | 'success' | 'error'

export interface ContactValues {
  kind: 'general' | 'quote'
  name: string
  phone: string
  email: string
  company: string
  service: string
  message: string
  website: string // honeypot
}

export const MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024
export const ATTACHMENT_EXTENSIONS = ['pdf', 'docx', 'xlsx', 'jpg', 'jpeg', 'png', 'webp']
const PHONE_RE = /^\+?[0-9\s\-()]{7,20}$/
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export function validateContact(
  values: ContactValues,
  file: File | null,
  t: (key: string) => string,
): Record<string, string> {
  const errors: Record<string, string> = {}
  if (values.name.trim().length < 2) errors.name = t('contact.form.v.name')
  const digits = values.phone.replace(/\D/g, '').length
  if (!PHONE_RE.test(values.phone.trim()) || digits < 7) errors.phone = t('contact.form.v.phone')
  if (values.email && !EMAIL_RE.test(values.email.trim())) errors.email = t('contact.form.v.email')
  // Quote requests may skip the message (the short homepage form); enquiries need one.
  if (values.kind !== 'quote' && values.message.trim().length < 10) errors.message = t('contact.form.v.message')
  if (file) {
    const ext = file.name.split('.').pop()?.toLowerCase() || ''
    if (!ATTACHMENT_EXTENSIONS.includes(ext)) errors.attachment = t('contact.form.v.fileType')
    else if (file.size > MAX_ATTACHMENT_BYTES) errors.attachment = t('contact.form.v.fileSize')
  }
  return errors
}

export function useContactForm(initial: Partial<ContactValues> = {}) {
  const { t } = useI18n()
  const route = useRoute()

  const values = reactive<ContactValues>({
    kind: 'general',
    name: '',
    phone: '',
    email: '',
    company: '',
    service: '',
    message: '',
    website: '',
    ...initial,
  })
  const file = ref<File | null>(null)
  const errors = ref<Record<string, string>>({})
  const status = ref<FormStatus>('idle')
  const formError = ref('')
  const token = ref('')
  const isStatic = useStaticData()
  const formEndpoint = useRuntimeConfig().public.formEndpoint as string

  // Once a field has an error, re-check it as the user corrects it.
  watch(
    [values, file],
    () => {
      const flagged = Object.keys(errors.value)
      if (!flagged.length) return
      const fresh = validateContact(values, file.value, t)
      errors.value = Object.fromEntries(flagged.filter((k) => fresh[k]).map((k) => [k, fresh[k]!]))
    },
    { deep: true },
  )

  async function loadToken() {
    if (isStatic) return
    try {
      const res = await apiFetch<{ token: string }>('/contact/token/')
      token.value = res.token
    } catch {
      token.value = ''
    }
  }

  function validate() {
    errors.value = validateContact(values, file.value, t)
    return Object.keys(errors.value).length === 0
  }

  async function submit(): Promise<boolean> {
    formError.value = ''
    if (!validate()) {
      status.value = 'error'
      formError.value = t('contact.form.errorFields')
      return false
    }
    status.value = 'submitting'
    if (isStatic) return submitStatic()
    if (!token.value) await loadToken()

    const body = new FormData()
    for (const [k, v] of Object.entries(values)) if (v) body.append(k, String(v).trim())
    body.append('token', token.value)
    body.append('source_page', route.fullPath.slice(0, 250))
    if (file.value) body.append('attachment', file.value)

    try {
      await apiFetch('/contact/', { method: 'POST', body })
      status.value = 'success'
      return true
    } catch (err) {
      const apiError = toApiError(err)
      status.value = 'error'
      if (apiError.fields) {
        errors.value = Object.fromEntries(Object.entries(apiError.fields).map(([k, msgs]) => [k, msgs[0] || '']))
        // An expired/invalid token is not something the user can fix in a field.
        if (errors.value.token) {
          formError.value = errors.value.token
          delete errors.value.token
          await loadToken()
        } else {
          formError.value = apiError.message || t('contact.form.errorFields')
        }
      } else if (apiError.code === 'throttled') {
        formError.value = t('contact.form.errorThrottled')
      } else if (apiError.code === 'network_error') {
        formError.value = t('contact.form.errorNetwork')
      } else {
        formError.value = t('contact.form.errorServer')
      }
      return false
    }
  }

  async function submitStatic(): Promise<boolean> {
    const body = new FormData()
    const { website, ...fields } = values
    for (const [k, v] of Object.entries(fields)) if (v) body.append(k, String(v).trim())
    body.append('source_page', route.fullPath.slice(0, 250))
    if (file.value) body.append('attachment', file.value)
    if (formEndpoint) {
      // FormSubmit conventions (Formspree ignores them): email subject, table layout, honeypot.
      body.append('_subject', `${values.kind === 'quote' ? 'Quote request' : 'Website enquiry'}: ${values.name.trim()}`)
      body.append('_template', 'table')
      body.append('_honey', website)
    } else {
      body.append('form-name', NETLIFY_FORM_NAME)
      if (website) body.append('website', website)
    }
    try {
      const res = await fetch(formEndpoint || '/', {
        method: 'POST',
        body,
        headers: formEndpoint ? { Accept: 'application/json' } : undefined,
      })
      if (!res.ok) throw new Error(String(res.status))
      if (formEndpoint) {
        const data = (await res.json().catch(() => ({}))) as { success?: string | boolean }
        if (data.success === false || data.success === 'false') throw new Error('rejected')
      }
      status.value = 'success'
      return true
    } catch (err) {
      status.value = 'error'
      formError.value = err instanceof TypeError ? t('contact.form.errorNetwork') : t('contact.form.errorServer')
      return false
    }
  }

  function reset() {
    Object.assign(values, { name: '', phone: '', email: '', company: '', message: '', website: '' })
    file.value = null
    errors.value = {}
    formError.value = ''
    status.value = 'idle'
    loadToken()
  }

  return { values, file, errors, status, formError, token, loadToken, validate, submit, reset }
}
