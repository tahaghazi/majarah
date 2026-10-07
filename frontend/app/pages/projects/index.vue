<script setup lang="ts">
import type { Paginated, ProjectCategory, ProjectSummary } from '~/types/api'

const { t } = useI18n()
const route = useRoute()

// Filter and page live in the URL: shareable, crawlable and server-rendered.
const category = computed(() => (typeof route.query.category === 'string' ? route.query.category : ''))
const page = computed(() => Math.max(1, Number(route.query.page) || 1))

const [{ data: categories }, { data, error, refresh, status }] = await Promise.all([
  useApi<ProjectCategory[]>('/project-categories/'),
  useApi<Paginated<ProjectSummary>>('/projects/', {
    query: () => ({ category: category.value || undefined, page: page.value, page_size: 12 }),
  }),
])

useUnavailableStatus(error)

const activeCategory = computed(() => categories.value?.find((c) => c.slug === category.value))

usePageSeo({
  page: 'projects',
  title: () => (activeCategory.value ? `${t('projects.seoTitle')}: ${activeCategory.value.title}` : t('projects.seoTitle')),
  description: () => t('projects.lead'),
})

// Zig-zag rhythm: wide/narrow, then narrow/wide.
const SPANS = ['lg:col-span-7', 'lg:col-span-5', 'lg:col-span-5', 'lg:col-span-7']

const filterLink = (slug?: string) => ({ path: '/projects', query: slug ? { category: slug } : {} })
const pageLink = (p: number) => ({ path: '/projects', query: { ...route.query, page: p > 1 ? p : undefined } })
</script>

<template>
  <div>
    <PageHero :title="$t('projects.title')" :lead="$t('projects.lead')" :crumbs="[{ label: $t('nav.projects') }]" />

    <section class="section pt-12! md:pt-16!">
      <div class="container-site">
        <nav v-if="categories?.length" :aria-label="$t('projects.filterLabel')" class="mb-12 border-b border-line">
          <ul class="-mb-px flex gap-1 overflow-x-auto">
            <li v-for="c in [{ slug: '', title: $t('projects.all') }, ...categories]" :key="c.slug">
              <NuxtLinkLocale
                :to="filterLink(c.slug)"
                :aria-current="category === c.slug ? 'page' : undefined"
                :class="[
                  'block border-b-2 px-4 py-4 font-display text-sm whitespace-nowrap transition-colors',
                  category === c.slug
                    ? 'border-gold-500 text-navy-900'
                    : 'border-transparent text-muted hover:border-line hover:text-navy-900',
                ]"
              >
                {{ c.title }}
              </NuxtLinkLocale>
            </li>
          </ul>
        </nav>

        <ErrorState v-if="error" @retry="refresh()" />
        <EmptyState
          v-else-if="data && !data.results.length"
          :text="category ? $t('projects.empty') : $t('projects.emptyAll')"
        >
          <BaseButton v-if="category" :to="filterLink()" variant="outline">{{ $t('projects.all') }}</BaseButton>
        </EmptyState>

        <div v-else-if="data" :class="{ 'opacity-60 transition-opacity': status === 'pending' }" :aria-busy="status === 'pending'">
          <ul class="grid gap-5 md:grid-cols-2 lg:grid-cols-12">
            <li
              v-for="(project, i) in data.results"
              :key="project.id"
              v-reveal="{ image: true, delay: (i % 2) * 90 }"
              :class="SPANS[i % SPANS.length]"
            >
              <ProjectCard
                :project="project"
                heading-level="h2"
                :size="i % 4 === 0 || i % 4 === 3 ? 'wide' : 'standard'"
                :sizes="i % 4 === 0 || i % 4 === 3 ? '(min-width: 1024px) 58vw, (min-width: 768px) 50vw, 100vw' : '(min-width: 1024px) 42vw, (min-width: 768px) 50vw, 100vw'"
                :eager="i < 2"
              />
            </li>
          </ul>

          <nav v-if="data.pages > 1" class="mt-16 flex items-center justify-between border-t border-line pt-8" aria-label="Pagination">
            <BaseButton v-if="data.previous" :to="pageLink(page - 1)" variant="outline">{{ $t('common.previous') }}</BaseButton>
            <span v-else />
            <p class="text-sm text-muted">{{ $t('common.page', { page: data.page, pages: data.pages }) }}</p>
            <BaseButton v-if="data.next" :to="pageLink(page + 1)" variant="outline">{{ $t('common.next') }}</BaseButton>
            <span v-else />
          </nav>
        </div>
      </div>
    </section>

    <CtaSection />
  </div>
</template>
