<script setup lang="ts">
import type { ProjectDetail } from '~/types/api'

const { t, locale } = useI18n()
const { data: project, error, refresh } = await useDetailPage<ProjectDetail>('projects')
useUnavailableStatus(error)

usePageSeo({
  title: () => project.value?.seo.title || project.value?.title,
  description: () => project.value?.seo.description || project.value?.summary,
  image: () => project.value?.seo.image || project.value?.cover_image?.url,
  type: 'article',
  noindex: () => !!project.value?.is_placeholder,
})

useSchemaOrg([
  {
    '@type': 'CreativeWork',
    name: () => project.value?.title,
    description: () => project.value?.summary,
    image: () => [project.value?.cover_image?.url, ...(project.value?.gallery.map((g) => g.image.url) || [])].filter(Boolean),
    creator: { '@id': `${useRuntimeConfig().public.siteUrl}/#organization` },
    locationCreated: () => (project.value?.location ? { '@type': 'Place', name: project.value.location } : undefined),
    dateCreated: () => project.value?.completion_date || undefined,
    genre: () => project.value?.category?.title,
  },
])

const crumbs = computed(() => [
  { label: t('nav.projects'), to: '/projects' },
  { label: project.value?.title || '' },
])

// Only facts that exist are shown — nothing is padded with invented values.
const facts = computed(() => {
  const p = project.value
  if (!p) return []
  return [
    { label: t('projects.category'), value: p.category?.title },
    { label: t('projects.location'), value: p.location },
    { label: t('projects.status'), value: t(`projects.statuses.${p.status}`) },
    { label: t('projects.started'), value: formatMonthYear(p.start_date, locale.value) },
    { label: t('projects.completed'), value: formatMonthYear(p.completion_date, locale.value) },
    { label: t('projects.client'), value: p.client },
    { label: t('projects.area'), value: p.area },
  ].filter((f) => f.value)
})
</script>

<template>
  <div>
    <div v-if="error" class="container-site section">
      <ErrorState @retry="refresh()" />
    </div>

    <article v-else-if="project">
      <header class="relative isolate flex min-h-[70svh] items-end overflow-hidden bg-navy-950 text-white">
        <MediaImage
          v-if="project.cover_image"
          :image="project.cover_image"
          :alt="project.cover_image.alt || project.title"
          sizes="100vw"
          eager
          preload
          class="absolute inset-0 -z-20 size-full object-cover"
        />
        <BrandLines v-else class="absolute inset-0 -z-20 size-full" />
        <div class="absolute inset-0 -z-10 bg-gradient-to-t from-navy-950 via-navy-950/55 to-navy-950/20" aria-hidden="true" />

        <div class="container-site w-full pt-[calc(var(--header-h)+2rem)] pb-14 md:pb-20">
          <Breadcrumbs :items="crumbs" />
          <div class="mt-[20svh] max-w-4xl">
            <PlaceholderBadge :show="project.is_placeholder" tone="dark" class="mb-6 bg-navy-950/60" />
            <h1 class="font-display text-4xl font-semibold text-white md:text-5xl">{{ project.title }}</h1>
            <p v-if="project.summary" class="mt-6 max-w-2xl text-lg text-blue-200">{{ project.summary }}</p>
          </div>
        </div>
      </header>

      <section v-if="facts.length" class="border-b border-line bg-surface" :aria-label="$t('projects.facts')">
        <dl class="container-site grid grid-cols-2 md:grid-cols-3 lg:flex lg:divide-x lg:divide-line rtl:lg:divide-x-reverse">
          <div v-for="fact in facts" :key="fact.label" class="py-6 pe-6 lg:flex-1 lg:px-6 lg:first:ps-0">
            <dt class="text-sm text-muted">{{ fact.label }}</dt>
            <dd class="mt-1 font-display font-medium text-navy-900">{{ fact.value }}</dd>
          </div>
        </dl>
      </section>

      <section class="section">
        <div class="container-site grid gap-16 lg:grid-cols-12">
          <div class="prose-site lg:col-span-7">
            <p v-for="(para, i) in project.description" :key="i">{{ para }}</p>
          </div>
          <aside class="space-y-12 lg:col-span-4 lg:col-start-9">
            <div v-if="project.scope.length">
              <h2 class="font-display text-xl font-semibold text-navy-900">{{ $t('projects.scope') }}</h2>
              <ul class="mt-6">
                <li v-for="item in project.scope" :key="item" class="flex gap-4 border-t border-line py-3 text-ink-soft">
                  <span class="mt-3 h-0.5 w-4 shrink-0 bg-gold-500" aria-hidden="true" />{{ item }}
                </li>
              </ul>
            </div>
            <div v-if="project.services.length">
              <h2 class="font-display text-xl font-semibold text-navy-900">{{ $t('projects.services') }}</h2>
              <ul class="mt-6 flex flex-wrap gap-2">
                <li v-for="s in project.services" :key="s.slug">
                  <NuxtLinkLocale
                    :to="`/services/${s.slug}`"
                    class="inline-block rounded-xs border border-line bg-surface px-3 py-2 text-sm text-ink-soft transition-colors hover:border-navy-900 hover:text-navy-900"
                  >
                    {{ s.title }}
                  </NuxtLinkLocale>
                </li>
              </ul>
            </div>
          </aside>
        </div>
      </section>

      <section v-if="project.gallery.length" class="pb-[var(--spacing-section)]" aria-labelledby="gallery-title">
        <div class="container-site">
          <SectionHeader id="gallery-title" :title="$t('projects.gallery')" />
          <ProjectGallery :images="project.gallery" :title="project.title" />
        </div>
      </section>

      <section v-if="project.related.length" class="section border-t border-line bg-surface" aria-labelledby="related-title">
        <div class="container-site">
          <SectionHeader id="related-title" :title="$t('projects.related')">
            <template #aside>
              <BaseButton to="/projects" variant="text" icon="arrow" class="mt-2">{{ $t('common.allProjects') }}</BaseButton>
            </template>
          </SectionHeader>
          <ul class="grid gap-5 md:grid-cols-3">
            <li v-for="r in project.related" :key="r.id">
              <ProjectCard :project="r" />
            </li>
          </ul>
        </div>
      </section>

      <CtaSection />
    </article>
  </div>
</template>
