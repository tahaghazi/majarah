<script setup lang="ts">
/**
 * Section heading block. The short gold rule before the title is the brand's
 * "line" — it marks where a new section of content starts.
 */
withDefaults(
  defineProps<{
    title: string
    /** id for the heading, so the section can reference it via aria-labelledby */
    id?: string
    lead?: string
    tag?: 'h1' | 'h2' | 'h3'
    tone?: 'light' | 'dark'
    align?: 'start' | 'split'
  }>(),
  { tag: 'h2', tone: 'light', align: 'start' },
)
</script>

<template>
  <header
    v-reveal
    :class="[
      align === 'split' ? 'grid gap-6 md:grid-cols-12 md:items-end' : 'max-w-3xl',
      'mb-12 md:mb-16',
    ]"
  >
    <div :class="align === 'split' ? 'md:col-span-7' : ''">
      <span class="mb-6 block h-0.5 w-12 bg-gold-500" aria-hidden="true" />
      <component
        :is="tag"
        :id="id"
        :class="[
          'font-display text-3xl font-semibold md:text-4xl',
          tone === 'dark' ? 'text-white' : 'text-navy-900',
        ]"
      >
        {{ title }}
      </component>
    </div>
    <div v-if="lead || $slots.aside" :class="align === 'split' ? 'md:col-span-5' : 'mt-5'">
      <p v-if="lead" :class="['text-lg', tone === 'dark' ? 'text-blue-200' : 'text-muted']">{{ lead }}</p>
      <slot name="aside" />
    </div>
  </header>
</template>
