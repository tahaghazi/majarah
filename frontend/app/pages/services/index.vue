<script setup lang="ts">
import type { ServiceSummary } from '~/types/api'

const { t } = useI18n()
const { data: services, error, refresh } = await useApi<ServiceSummary[]>('/services/')
useUnavailableStatus(error)

usePageSeo({ page: 'services', title: () => t('services.seoTitle'), description: () => t('services.lead') })

useSchemaOrg([
  defineItemList({
    itemListElement: () =>
      (services.value || []).map((s, i) => ({ position: i + 1, name: s.title, url: `/services/${s.slug}` })),
  }),
])
</script>

<template>
  <div>
    <PageHero :title="$t('services.title')" :lead="$t('services.lead')" :crumbs="[{ label: $t('nav.services') }]" />

    <section class="section">
      <div class="container-site">
        <ErrorState v-if="error" @retry="refresh()" />
        <EmptyState v-else-if="!services?.length" :text="$t('services.empty')" />
        <ul v-else class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          <li v-for="(service, i) in services" :key="service.id" v-reveal="{ delay: (i % 3) * 90 }">
            <ServiceSheet :service="service" heading-level="h2" />
          </li>
        </ul>
      </div>
    </section>

    <CtaSection />
  </div>
</template>
