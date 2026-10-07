<script setup lang="ts">
import type { Statistic } from '~/types/api'

/**
 * A headline figure that rolls up when it scrolls into view. Demo figures are
 * flagged placeholder and disappear from the public site at launch, along with
 * all other placeholder content.
 */
defineProps<{ stat: Statistic; tone?: 'light' | 'dark' }>()
</script>

<template>
  <div class="flex flex-col gap-3">
    <span
      dir="ltr"
      :class="[
        'font-display text-5xl leading-none font-semibold tabular-nums rtl:text-end',
        tone === 'dark' ? 'text-white' : 'text-navy-900',
      ]"
    >
      {{ stat.prefix }}<CountUp :value="stat.value" />{{ stat.suffix }}
    </span>
    <span :class="['h-0.5 w-8', tone === 'dark' ? 'bg-gold-400' : 'bg-gold-500']" aria-hidden="true" />
    <span :class="tone === 'dark' ? 'text-blue-200' : 'text-muted'">{{ stat.label }}</span>
    <PlaceholderBadge :show="stat.is_placeholder" :tone="tone" class="self-start" />
  </div>
</template>
