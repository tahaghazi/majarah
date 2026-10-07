<script setup lang="ts">
import type { NuxtError } from '#app'

const props = defineProps<{ error: NuxtError }>()
const { t, locale } = useI18n()
const localePath = useLocalePath()
const is404 = computed(() => props.error.statusCode === 404)

// error.vue replaces app.vue, so load the shared site data here too
// (header/footer degrade gracefully if the API is the thing that failed).
await useSiteData()

useSeoMeta({
  title: () => `${is404.value ? t('states.notFoundTitle') : t('states.serverTitle')} | ${t('brand.name')}`,
  robots: 'noindex, follow',
})
useHead({
  htmlAttrs: { lang: locale, dir: () => (locale.value === 'ar' ? 'rtl' : 'ltr') },
})

const goHome = () => clearError({ redirect: localePath('/') })
</script>

<template>
  <NuxtLayout>
    <section class="grain relative isolate overflow-hidden bg-navy-950 text-white">
      <BrandLines class="absolute inset-0 -z-10 size-full opacity-60" />
      <div class="container-site pt-header flex min-h-[80svh] flex-col justify-center pb-24">
        <p class="font-display text-7xl font-semibold text-gold-400 md:text-8xl" aria-hidden="true">{{ error.statusCode }}</p>
        <h1 class="mt-6 font-display text-4xl font-semibold text-white">
          {{ is404 ? $t('states.notFoundTitle') : $t('states.serverTitle') }}
        </h1>
        <p class="mt-4 max-w-xl text-lg text-blue-200">{{ is404 ? $t('states.notFoundText') : $t('states.serverText') }}</p>
        <div class="mt-10 flex flex-wrap gap-4">
          <BaseButton variant="accent" size="lg" @click="goHome">
            {{ $t('states.home') }}
          </BaseButton>
          <BaseButton v-if="is404" to="/projects" variant="outline-light" size="lg">{{ $t('common.allProjects') }}</BaseButton>
        </div>
      </div>
    </section>
  </NuxtLayout>
</template>
