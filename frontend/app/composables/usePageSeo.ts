interface PageSeoInput {
  /** Key of a fixed page whose SEO can be overridden in Django admin (home, about…). */
  page?: string
  title?: MaybeRefOrGetter<string | null | undefined>
  description?: MaybeRefOrGetter<string | null | undefined>
  image?: MaybeRefOrGetter<string | null | undefined>
  type?: 'website' | 'article'
  noindex?: MaybeRefOrGetter<boolean>
}

/**
 * Per-page metadata: title, description, Open Graph and X cards.
 * Canonical and hreflang links come from the i18n head in app.vue.
 * Precedence: admin page override → page-provided value → site default.
 */
export function usePageSeo(input: PageSeoInput) {
  const site = useSite()
  const { t } = useI18n()
  const config = useRuntimeConfig()

  const override = computed(() => (input.page ? site.value?.pages?.[input.page] : undefined))
  const brand = computed(() => site.value?.company.name || t('brand.name'))

  const title = computed(() => override.value?.title || toValue(input.title) || '')
  const description = computed(
    () =>
      override.value?.description ||
      toValue(input.description) ||
      site.value?.settings.default_seo_description ||
      site.value?.company.description ||
      '',
  )
  const image = computed(
    () =>
      override.value?.image ||
      toValue(input.image) ||
      site.value?.settings.default_og_image ||
      `${config.public.siteUrl}/og-default.jpg`,
  )
  const fullTitle = computed(() => (title.value ? `${title.value} | ${brand.value}` : brand.value))

  useSeoMeta({
    title: fullTitle,
    description: () => truncate(description.value, 160),
    ogTitle: fullTitle,
    ogDescription: () => truncate(description.value, 200),
    ogImage: image,
    ogType: input.type || 'website',
    ogSiteName: brand,
    twitterCard: 'summary_large_image',
    twitterTitle: fullTitle,
    twitterDescription: () => truncate(description.value, 200),
    twitterImage: image,
    robots: () => (toValue(input.noindex) ? 'noindex, follow' : 'index, follow, max-image-preview:large'),
  })
}
