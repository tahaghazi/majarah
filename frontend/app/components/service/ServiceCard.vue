<script setup lang="ts">
import type { ServiceSummary } from '~/types/api'

/**
 * A cell in the services grid. Cells share hairline borders (drawn by the
 * parent grid) instead of floating as separate cards; on hover the cell fills
 * with navy and the gold line extends — the logo's line motif.
 */
defineProps<{ service: ServiceSummary; headingLevel?: 'h2' | 'h3' }>()
</script>

<template>
  <article class="service-cell group relative flex h-full flex-col bg-surface p-8 transition-colors duration-500 hover:bg-navy-900 md:p-10">
    <div class="flex items-start justify-between gap-4">
      <span class="text-blue-700 transition-colors duration-500 group-hover:text-gold-400">
        <BrandIcon :name="service.icon" :size="40" />
      </span>
      <PlaceholderBadge :show="service.is_placeholder" />
    </div>
    <component
      :is="headingLevel || 'h3'"
      class="mt-10 font-display text-xl font-medium text-navy-900 transition-colors duration-500 group-hover:text-white"
    >
      <NuxtLinkLocale :to="`/services/${service.slug}`" class="after:absolute after:inset-0 focus:outline-none">
        {{ service.title }}
      </NuxtLinkLocale>
    </component>
    <p class="mt-3 flex-1 text-muted transition-colors duration-500 group-hover:text-blue-200">
      {{ service.short_description }}
    </p>
    <div class="mt-8 flex items-center gap-3 text-sm font-medium text-blue-700 transition-colors duration-500 group-hover:text-gold-400">
      <span class="h-px w-8 bg-current transition-[width] duration-500 group-hover:w-14" aria-hidden="true" />
      {{ $t('common.learnMore') }}
    </div>
  </article>
</template>

<style scoped>
/* Keyboard focus: outline the whole cell since the link covers it */
.service-cell:has(a:focus-visible) {
  outline: 2px solid var(--color-gold-500);
  outline-offset: -2px;
}
</style>
