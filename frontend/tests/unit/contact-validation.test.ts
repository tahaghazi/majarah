import { describe, expect, it } from 'vitest'
import { MAX_ATTACHMENT_BYTES, validateContact, type ContactValues } from '../../app/composables/useContactForm'

const t = (key: string) => key
const valid: ContactValues = {
  kind: 'quote',
  name: 'Sara Ahmed',
  phone: '+966 50 000 0000',
  email: 'sara@example.com',
  company: '',
  service: '',
  message: 'We need a quote for a two-storey villa.',
  website: '',
}
const file = (name: string, size: number) => ({ name, size }) as File

describe('validateContact', () => {
  it('accepts a complete, valid submission', () => {
    expect(validateContact(valid, null, t)).toEqual({})
  })

  it('requires name, phone and message for general enquiries', () => {
    const errors = validateContact({ ...valid, kind: 'general', name: ' ', phone: '', message: 'short' }, null, t)
    expect(Object.keys(errors).sort()).toEqual(['message', 'name', 'phone'])
  })

  it('lets quote requests (the short homepage form) skip the message', () => {
    expect(validateContact({ ...valid, kind: 'quote', message: '' }, null, t)).toEqual({})
  })

  it('rejects phone numbers with letters or too few digits', () => {
    expect(validateContact({ ...valid, phone: 'call me' }, null, t).phone).toBeDefined()
    expect(validateContact({ ...valid, phone: '12-34' }, null, t).phone).toBeDefined()
  })

  it('treats email as optional but validates its format when given', () => {
    expect(validateContact({ ...valid, email: '' }, null, t).email).toBeUndefined()
    expect(validateContact({ ...valid, email: 'not-an-email' }, null, t).email).toBeDefined()
  })

  it('accepts supported attachments and rejects others', () => {
    expect(validateContact(valid, file('drawings.pdf', 1024), t).attachment).toBeUndefined()
    expect(validateContact(valid, file('photo.JPG', 1024), t).attachment).toBeUndefined()
    expect(validateContact(valid, file('setup.exe', 1024), t).attachment).toBe('contact.form.v.fileType')
  })

  it('rejects attachments over the size limit', () => {
    expect(validateContact(valid, file('plans.pdf', MAX_ATTACHMENT_BYTES + 1), t).attachment).toBe(
      'contact.form.v.fileSize',
    )
  })
})
