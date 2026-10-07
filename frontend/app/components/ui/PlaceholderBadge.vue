<script setup lang="ts">
/**
 * Marker on CMS items flagged as placeholder/demo. Shown only when a reviewer
 * adds `?review` to the URL while "Preview placeholder content" is enabled, so
 * it never appears for ordinary visitors or after launch.
 */
defineProps<{ show?: boolean; tone?: 'light' | 'dark' }>()
const preview = usePlaceholderPreview()
</script>

<template>
  <span
    v-if="show && preview"
    :title="$t('common.sampleTitle')"
    :class="[
      'inline-flex items-center gap-1.5 rounded-xs border border-dashed px-2 py-0.5 text-xs font-medium',
      tone === 'dark' ? 'border-gold-400/70 text-gold-200' : 'border-gold-600/60 bg-gold-200/40 text-gold-700',
    ]"
  >
    <span class="size-1.5 rounded-full bg-current" aria-hidden="true" />
    {{ $t('common.sample') }}
  </span>
</template>
