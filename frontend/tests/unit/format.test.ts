import { describe, expect, it } from 'vitest'
import { formatMonthYear, formatNumber, formatTime, stepNumber, telHref, truncate, whatsappHref } from '../../app/utils/format'

describe('truncate', () => {
  it('leaves short text untouched', () => {
    expect(truncate('Short text', 50)).toBe('Short text')
  })
  it('cuts on a word boundary and adds an ellipsis', () => {
    const out = truncate('The quick brown fox jumps over the lazy dog', 20)
    expect(out.endsWith('…')).toBe(true)
    expect(out.length).toBeLessThanOrEqual(20)
    expect(out).toBe('The quick brown fox…')
  })
  it('handles empty input', () => {
    expect(truncate('', 10)).toBe('')
  })
})

describe('contact links', () => {
  it('builds tel: links with digits and a leading plus only', () => {
    expect(telHref('+966 (50) 123-4567')).toBe('tel:+966501234567')
  })
  it('builds wa.me links with digits only', () => {
    expect(whatsappHref('+966 50 123 4567')).toBe('https://wa.me/966501234567')
    expect(whatsappHref('966501234567', 'مرحبا')).toBe(`https://wa.me/966501234567?text=${encodeURIComponent('مرحبا')}`)
  })
})

describe('locale formatting', () => {
  it('formats month and year in both languages', () => {
    expect(formatMonthYear('2025-03-15', 'en')).toBe('March 2025')
    expect(formatMonthYear('2025-03-15', 'ar')).toContain('2025')
  })
  it('returns an empty string for missing or invalid dates', () => {
    expect(formatMonthYear(null, 'en')).toBe('')
    expect(formatMonthYear('not-a-date', 'en')).toBe('')
  })
  it('keeps Western digits for figures in Arabic', () => {
    expect(formatNumber(1500, 'ar')).toMatch(/1.?500/)
    expect(formatNumber(1500, 'en')).toBe('1,500')
  })
  it('formats opening times', () => {
    expect(formatTime('08:00', 'en').toLowerCase()).toContain('8:00')
    expect(formatTime(null, 'en')).toBe('')
  })
})

describe('stepNumber', () => {
  it('pads process steps to two digits', () => {
    expect(stepNumber(0)).toBe('01')
    expect(stepNumber(9)).toBe('10')
  })
})
