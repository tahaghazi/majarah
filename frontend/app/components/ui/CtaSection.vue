<script setup lang="ts">
/**
 * Closing conversion block, editable from Website settings (CTA title/text).
 * The three lines from the hero return and draw toward the tower as the
 * section arrives, closing the story. `quick` adds the three-field quote form.
 */
const props = defineProps<{ title?: string; text?: string; service?: string; quick?: boolean }>()
const site = useSite()
const { t } = useI18n()
const heading = computed(() => props.title || site.value?.settings.cta_title || t('cta.title'))
const body = computed(() => props.text || site.value?.settings.cta_text || t('cta.text'))
const quoteLink = computed(() => ({
  path: '/contact',
  query: { type: 'quote', ...(props.service ? { service: props.service } : {}) },
}))
const company = computed(() => site.value?.company)
</script>

<template>
  <section class="grain relative isolate overflow-hidden bg-navy-950 text-white" aria-labelledby="cta-title">
    <BrandLines draw-on-view class="absolute inset-0 -z-10 size-full opacity-80" />
    <div
      class="absolute inset-0 -z-10 bg-[radial-gradient(60%_70%_at_75%_60%,rgb(29_85_146/0.35),transparent_70%)] rtl:bg-[radial-gradient(60%_70%_at_25%_60%,rgb(29_85_146/0.35),transparent_70%)]"
      aria-hidden="true"
    />
    <div class="container-site grid items-center gap-12 py-24 md:py-32" :class="{ 'lg:grid-cols-12': quick }">
      <div v-reveal :class="quick ? 'lg:col-span-6' : 'max-w-2xl'">
        <span class="mb-6 block h-0.5 w-12 bg-gold-400" aria-hidden="true" />
        <h2 id="cta-title" class="font-display text-[clamp(2.2rem,1.4rem+2.8vw,3.6rem)] leading-[1.15] font-semibold text-white">
          {{ heading }}
        </h2>
        <p class="mt-6 max-w-xl text-lg text-blue-200">{{ body }}</p>
        <div class="mt-10 flex flex-wrap gap-4">
          <BaseButton v-if="!quick" :to="quoteLink" variant="accent" size="lg" icon="arrow">{{ $t('cta.primary') }}</BaseButton>
          <BaseButton to="/contact" variant="outline-light" size="lg">{{ $t('cta.secondary') }}</BaseButton>
          <BaseButton
            v-if="company?.whatsapp"
            :href="whatsappHref(company.whatsapp)"
            external
            variant="outline-light"
            size="lg"
            icon="whatsapp"
            :icon-end="false"
          >
            {{ $t('actions.whatsapp') }}
          </BaseButton>
        </div>
      </div>
      <div v-if="quick" v-reveal="{ delay: 120 }" class="lg:col-span-5 lg:col-start-8">
        <QuickQuote />
      </div>
    </div>
  </section>
</template>
