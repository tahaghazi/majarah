/** Pure formatting helpers (auto-imported by Nuxt). */

export function truncate(text: string, max: number): string {
  if (!text || text.length <= max) return text || ''
  const cut = text.slice(0, max - 1)
  // Cut already ends on a word boundary: keep the whole last word.
  if (text.charAt(max - 1) === ' ') return `${cut.trim()}…`
  const lastSpace = cut.lastIndexOf(' ')
  return `${(lastSpace > max * 0.6 ? cut.slice(0, lastSpace) : cut).trim()}…`
}

/** "tel:" href with only digits and a leading plus. */
export function telHref(phone: string): string {
  return `tel:${phone.replace(/[^\d+]/g, '')}`
}

/** WhatsApp click-to-chat link (wa.me requires digits only, no plus). */
export function whatsappHref(number: string, text?: string): string {
  const digits = number.replace(/\D/g, '')
  const q = text ? `?text=${encodeURIComponent(text)}` : ''
  return `https://wa.me/${digits}${q}`
}

/** Locale-aware date, e.g. "مارس ٢٠٢٥" / "March 2025". */
export function formatMonthYear(iso: string | null | undefined, locale: string): string {
  if (!iso) return ''
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  return new Intl.DateTimeFormat(locale === 'ar' ? 'ar-SA-u-ca-gregory-nu-latn' : 'en-GB', {
    month: 'long',
    year: 'numeric',
  }).format(d)
}

/** Format a number for display; Arabic UI keeps Western digits for clarity in figures. */
export function formatNumber(value: number, locale: string): string {
  return new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en-GB').format(value)
}

/** "08:00" → "8:00 ص" / "8:00 AM" */
export function formatTime(hhmm: string | null, locale: string): string {
  if (!hhmm) return ''
  const [h, m] = hhmm.split(':').map(Number)
  const d = new Date(2000, 0, 1, h, m)
  return new Intl.DateTimeFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en-GB', {
    hour: 'numeric',
    minute: '2-digit',
    hour12: true,
  }).format(d)
}

/** Two-digit step number in the reading direction's numerals: 01, 02… */
export function stepNumber(index: number): string {
  return String(index + 1).padStart(2, '0')
}
