<script setup lang="ts">
const { t } = useI18n()
const i18nHead = useLocaleHead({ seo: true })
const config = useRuntimeConfig()
const isStatic = useStaticData()

// Site-wide data, fetched once per locale and shared by every page.
await useSiteData()
const site = useSite()

useHead({
  htmlAttrs: {
    lang: () => i18nHead.value.htmlAttrs?.lang,
    dir: () => i18nHead.value.htmlAttrs?.dir,
  },
  link: () => [...(i18nHead.value.link || [])],
  meta: () => [
    ...(i18nHead.value.meta || []),
    ...(site.value?.settings.google_site_verification
      ? [{ name: 'google-site-verification', content: site.value.settings.google_site_verification }]
      : []),
  ],
  // Enables scroll-reveal styles only when JS runs (content is never hidden without it).
  script: [
    {
      // Runs before first paint: enables scroll-reveal styles (content is never hidden without JS),
      // and decides whether the logo entrance plays: once per visit, on the home page only.
      innerHTML:
        "(function(d){d.classList.add('js');try{var p=location.pathname;" +
        "if(p.length>1&&p.charAt(p.length-1)==='/')p=p.slice(0,-1);" +
        "if((p==='/'||p==='/en')&&!sessionStorage.getItem('mj-intro')){d.classList.add('mj-intro');" +
        "sessionStorage.setItem('mj-intro','1')}}catch(e){}})(document.documentElement)",
      tagPosition: 'head',
    },
  ],
  titleTemplate: (title?: string) => title || t('brand.name'),
})

// Organization / LocalBusiness structured data — built only from real data in the CMS.
const company = computed(() => site.value?.company)
useSchemaOrg([
  defineOrganization({
    // Same @id as the module's site identity, so the two merge into one node.
    '@id': `${config.public.siteUrl}/#organization`,
    '@type': ['Organization', 'GeneralContractor'],
    name: () => company.value?.name || t('brand.name'),
    logo: `${config.public.siteUrl}/brand/logo-full.png`,
    // Placeholder copy must never reach search engines as a factual claim.
    description: () => (company.value && !company.value.is_placeholder ? company.value.description : undefined),
    telephone: () => company.value?.phone || undefined,
    email: () => company.value?.email || undefined,
    foundingDate: () => (company.value?.founded_year ? String(company.value.founded_year) : undefined),
    // Getter is resolved reactively by nuxt-schema-org; its typings only model static arrays here.
    sameAs: (() => company.value?.social_links.map((s) => s.url) || []) as unknown as string[],
    address: () =>
      company.value?.address || company.value?.city
        ? {
            streetAddress: company.value?.address || undefined,
            addressLocality: company.value?.city || undefined,
            addressRegion: company.value?.region || undefined,
            postalCode: company.value?.postal_code || undefined,
            addressCountry: company.value?.country_code || undefined,
          }
        : undefined,
  }),
  defineWebSite({ name: () => company.value?.name || t('brand.name'), inLanguage: ['ar', 'en'] }),
  defineWebPage(),
])
</script>

<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
  <NetlifyFormBlueprint v-if="isStatic && !config.public.formEndpoint" />
</template>
