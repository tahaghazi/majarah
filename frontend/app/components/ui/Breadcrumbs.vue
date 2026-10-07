<script setup lang="ts">
import type { Crumb } from '~/types/ui'

/** Visible breadcrumb trail + matching schema.org BreadcrumbList. */
const props = withDefaults(defineProps<{ items: Crumb[]; tone?: 'light' | 'dark' }>(), { tone: 'dark' })
const { t } = useI18n()
const localePath = useLocalePath()

const trail = computed<Crumb[]>(() => [{ label: t('nav.home'), to: '/' }, ...props.items])

useSchemaOrg([
  defineBreadcrumb({
    itemListElement: () =>
      trail.value.map((c) => ({ name: c.label, item: c.to ? localePath(c.to) : undefined })),
  }),
])
</script>

<template>
  <nav :aria-label="$t('nav.breadcrumb')">
    <ol
      :class="[
        'flex flex-wrap items-center gap-x-2 gap-y-1 text-sm',
        tone === 'dark' ? 'text-blue-200' : 'text-muted',
      ]"
    >
      <li v-for="(crumb, i) in trail" :key="i" class="flex items-center gap-2">
        <NuxtLinkLocale
          v-if="crumb.to && i < trail.length - 1"
          :to="crumb.to"
          :class="['transition-colors', tone === 'dark' ? 'hover:text-white' : 'hover:text-navy-900']"
        >
          {{ crumb.label }}
        </NuxtLinkLocale>
        <span v-else aria-current="page" :class="tone === 'dark' ? 'text-white' : 'text-ink'">{{ crumb.label }}</span>
        <BrandIcon v-if="i < trail.length - 1" name="chevron" :size="14" class="flip-rtl opacity-60" />
      </li>
    </ol>
  </nav>
</template>
