<script setup lang="ts">
const { t } = useI18n()
const site = useSite()
const company = computed(() => site.value?.company)

usePageSeo({ page: 'contact', title: () => t('contact.seoTitle'), description: () => t('contact.lead') })
useSchemaOrg([defineWebPage({ '@type': 'ContactPage' })])

// Map: a keyless Google Maps embed, only when real coordinates exist.
const mapSrc = computed(() => {
  const c = company.value
  if (c?.latitude == null || c?.longitude == null) return ''
  return `https://maps.google.com/maps?q=${c.latitude},${c.longitude}&z=15&output=embed`
})
</script>

<template>
  <div>
    <PageHero :title="$t('contact.title')" :lead="$t('contact.lead')" :crumbs="[{ label: $t('nav.contact') }]" />

    <section class="section">
      <div class="container-site grid gap-12 lg:grid-cols-12 lg:gap-16">
        <div class="bg-surface p-6 shadow-panel sm:p-10 lg:col-span-7">
          <ContactForm />
        </div>
        <aside class="lg:col-span-5">
          <ContactDetails :company="company" />
        </aside>
      </div>
    </section>

    <section :aria-label="$t('contact.mapTitle')">
      <iframe
        v-if="mapSrc"
        :src="mapSrc"
        :title="$t('contact.mapTitle')"
        class="block h-[28rem] w-full border-0 grayscale-[35%]"
        loading="lazy"
        referrerpolicy="no-referrer-when-downgrade"
      />
      <div v-else class="relative isolate flex h-72 items-center justify-center overflow-hidden bg-navy-950">
        <BrandLines class="absolute inset-0 -z-10 size-full opacity-40" :tower="false" />
        <p class="flex items-center gap-3 px-6 text-center text-blue-200">
          <BrandIcon name="pin" class="text-gold-400" />{{ $t('contact.mapPending') }}
        </p>
      </div>
    </section>
  </div>
</template>
