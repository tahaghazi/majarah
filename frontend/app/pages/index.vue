<script setup lang="ts">
import type { HomePayload } from '~/types/api'

/**
 * Landing page. Story order: impress (hero) → explain (statement, services)
 * → prove (projects, process, why us, figures, clients) → convert (closing
 * section with the quick-quote form). Light and dark sections alternate.
 */
const { t } = useI18n()
const site = useSite()
// One request for all home content (Django aggregates and caches it).
const { data, error, refresh } = await useApi<HomePayload>('/pages/home/')
useUnavailableStatus(error)

usePageSeo({ page: 'home', title: () => t('home.seoTitle') })

const statement = computed(() => site.value?.settings.statement || t('home.statement.text'))
</script>

<template>
  <div>
    <HomeHero :settings="site?.settings" :services="site?.navigation.services" />

    <div v-if="error" class="container-site section">
      <ErrorState @retry="refresh()" />
    </div>

    <template v-else-if="data">
      <StatementReveal
        :text="statement"
        :description="data.intro.description"
        :is-placeholder="data.intro.is_placeholder"
      />
      <ServicesRail :services="data.services" />
      <HomeProjects :projects="data.projects" />
      <HomeProcess v-if="data.process.length" :steps="data.process" />
      <HomeWhyUs v-if="data.advantages.length" :items="data.advantages" />
      <HomeStats v-if="data.statistics.length" :stats="data.statistics" />
      <HomeTestimonials v-if="data.testimonials.length" :testimonials="data.testimonials" />
    </template>

    <CtaSection quick />
  </div>
</template>
