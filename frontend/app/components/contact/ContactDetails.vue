<script setup lang="ts">
import type { Company } from '~/types/api'

const props = defineProps<{ company: Company | null | undefined }>()
const { t, locale } = useI18n()

const address = computed(() =>
  [props.company?.address, props.company?.city, props.company?.region].filter(Boolean).join(locale.value === 'ar' ? '، ' : ', '),
)
const hasDetails = computed(() => !!(props.company?.phone || props.company?.email || address.value))

// Group identical consecutive days ("Sunday – Thursday 8:00 AM – 5:00 PM").
const hours = computed(() => {
  const rows = [...(props.company?.working_hours || [])].sort((a, b) => ((a.day + 1) % 7) - ((b.day + 1) % 7))
  const groups: { from: number; to: number; text: string }[] = []
  for (const r of rows) {
    const text = r.is_closed ? t('contact.closed') : `${formatTime(r.opens, locale.value)} – ${formatTime(r.closes, locale.value)}`
    const last = groups[groups.length - 1]
    if (last && last.text === text) last.to = r.day
    else groups.push({ from: r.day, to: r.day, text })
  }
  return groups.map((g) => ({
    days: g.from === g.to ? t(`days.${g.from}`) : `${t(`days.${g.from}`)} – ${t(`days.${g.to}`)}`,
    text: g.text,
  }))
})
</script>

<template>
  <div class="space-y-10">
    <div>
      <h2 class="font-display text-2xl font-semibold text-navy-900">{{ $t('contact.details') }}</h2>
      <PlaceholderBadge :show="company?.is_placeholder" class="mt-3" />
    </div>

    <p v-if="!hasDetails" class="border-s-2 border-gold-500 ps-4 text-muted">{{ $t('contact.detailsPending') }}</p>

    <dl v-else class="space-y-6">
      <div v-if="company?.phone" class="flex gap-4">
        <BrandIcon name="phone" class="mt-1 shrink-0 text-gold-500" />
        <div>
          <dt class="text-sm text-muted">{{ $t('contact.phone') }}</dt>
          <dd class="font-display text-lg text-navy-900" dir="ltr">
            <a :href="telHref(company.phone)" class="hover:text-blue-700">{{ company.phone }}</a>
            <template v-if="company.phone_secondary">
              <br /><a :href="telHref(company.phone_secondary)" class="hover:text-blue-700">{{ company.phone_secondary }}</a>
            </template>
          </dd>
        </div>
      </div>
      <div v-if="company?.email" class="flex gap-4">
        <BrandIcon name="mail" class="mt-1 shrink-0 text-gold-500" />
        <div>
          <dt class="text-sm text-muted">{{ $t('contact.email') }}</dt>
          <dd class="font-display text-lg text-navy-900">
            <a :href="`mailto:${company.email}`" class="break-all hover:text-blue-700">{{ company.email }}</a>
            <template v-if="company.email_secondary">
              <br /><a :href="`mailto:${company.email_secondary}`" class="break-all hover:text-blue-700">{{ company.email_secondary }}</a>
            </template>
          </dd>
        </div>
      </div>
      <div v-if="address" class="flex gap-4">
        <BrandIcon name="pin" class="mt-1 shrink-0 text-gold-500" />
        <div>
          <dt class="text-sm text-muted">{{ $t('contact.address') }}</dt>
          <dd class="text-ink">{{ address }}</dd>
          <dd v-if="company?.map_url" class="mt-2">
            <a :href="company.map_url" target="_blank" rel="noopener noreferrer" class="text-sm text-blue-700 underline-offset-4 hover:underline">
              {{ $t('contact.directions') }}
            </a>
          </dd>
        </div>
      </div>
    </dl>

    <BaseButton
      v-if="company?.whatsapp"
      :href="whatsappHref(company.whatsapp)"
      external
      variant="outline"
      icon="whatsapp"
      :icon-end="false"
      class="w-full sm:w-auto"
    >
      {{ $t('contact.whatsapp') }}
    </BaseButton>

    <div v-if="hours.length">
      <h3 class="mb-4 font-display text-sm font-medium text-ink">{{ $t('contact.hours') }}</h3>
      <dl class="divide-y divide-line border-y border-line text-sm">
        <div v-for="h in hours" :key="h.days" class="flex justify-between gap-4 py-3">
          <dt class="text-ink-soft">{{ h.days }}</dt>
          <dd class="text-ink" :class="{ 'text-muted': h.text === $t('contact.closed') }">{{ h.text }}</dd>
        </div>
      </dl>
    </div>

    <div v-if="company?.social_links.length">
      <h3 class="mb-4 font-display text-sm font-medium text-ink">{{ $t('contact.follow') }}</h3>
      <ul class="flex flex-wrap gap-2">
        <li v-for="s in company.social_links" :key="s.url">
          <a
            :href="s.url"
            target="_blank"
            rel="noopener noreferrer"
            :aria-label="s.platform"
            class="inline-flex size-11 items-center justify-center rounded-xs border border-line text-navy-900 transition-colors hover:border-navy-900 hover:bg-navy-900 hover:text-white"
          >
            <BrandIcon :name="s.platform" :size="18" />
          </a>
        </li>
      </ul>
    </div>
  </div>
</template>
