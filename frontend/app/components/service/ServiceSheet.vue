<script setup lang="ts">
import type { ServiceSummary } from '~/types/api'

/**
 * A service card: the service photo on top (or, without a photo, a drafting
 * grid with a line icon that draws itself), an icon tab bridging the photo and
 * the text, then title, summary and the first scope items.
 */
withDefaults(
  defineProps<{
    service: ServiceSummary
    headingLevel?: 'h2' | 'h3'
    /** Fill the parent's height instead of keeping a 4:5 sheet ratio */
    fill?: boolean
  }>(),
  { headingLevel: 'h3', fill: false },
)
</script>

<template>
  <article
    :class="[
      'sheet group relative flex flex-col border border-line bg-surface transition-shadow duration-500 hover:shadow-lift',
      fill ? 'h-full' : 'min-h-[34rem]',
    ]"
  >
    <div class="sheet-media relative min-h-44 flex-1 overflow-hidden bg-navy-900">
      <template v-if="service.cover_image">
        <MediaImage
          :image="service.cover_image"
          alt=""
          sizes="(min-width: 1024px) 26rem, (min-width: 640px) 22rem, 82vw"
          class="absolute inset-0 size-full object-cover transition-transform duration-[1.2s] ease-out-quart group-hover:scale-105"
        />
        <div class="absolute inset-0 bg-gradient-to-t from-navy-950/70 via-transparent to-transparent" aria-hidden="true" />
      </template>
      <div v-else class="blueprint-light absolute inset-0 grid place-items-center" aria-hidden="true">
        <BrandIcon :name="service.icon" :size="72" draw class="text-blue-700" />
      </div>
      <PlaceholderBadge :show="service.is_placeholder" tone="dark" class="absolute end-4 top-4 bg-navy-950/60" />
    </div>

    <div :class="['relative px-7 pb-7', service.cover_image ? 'pt-11' : 'pt-7']">
      <!-- Icon tab centred on the photo's bottom edge -->
      <span
        v-if="service.cover_image"
        class="absolute start-6 -top-7 z-10 grid size-14 place-items-center bg-navy-900 text-gold-400 shadow-lift transition-colors duration-500 group-hover:bg-gold-400 group-hover:text-navy-950"
        aria-hidden="true"
      >
        <BrandIcon :name="service.icon" :size="28" />
      </span>
      <component
        :is="headingLevel"
        class="font-display text-xl font-medium text-navy-900 transition-colors duration-500 group-hover:text-blue-700"
      >
        <NuxtLinkLocale :to="`/services/${service.slug}`" class="after:absolute after:inset-0 focus:outline-none">
          {{ service.title }}
        </NuxtLinkLocale>
      </component>
      <p class="mt-2 line-clamp-2 text-sm text-muted">{{ service.short_description }}</p>
      <ul v-if="service.highlights?.length" class="mt-4 grid gap-2 text-sm text-ink-soft">
        <li v-for="h in service.highlights" :key="h" class="flex items-start gap-3">
          <span class="mt-2.5 h-px w-4 shrink-0 bg-gold-500" aria-hidden="true" />
          <span>{{ h }}</span>
        </li>
      </ul>
      <span class="mt-5 flex items-center gap-3 text-sm font-medium text-blue-700">
        <span class="h-px w-8 bg-current transition-[width] duration-500 group-hover:w-16" aria-hidden="true" />
        {{ $t('common.learnMore') }}
      </span>
    </div>
  </article>
</template>

<style scoped>
.sheet:has(a:focus-visible) {
  outline: 2px solid var(--color-gold-500);
  outline-offset: 3px;
}
</style>
