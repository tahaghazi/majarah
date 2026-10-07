<script setup lang="ts">
import type { ServiceDetail } from '~/types/api'

const { t } = useI18n()
const site = useSite()
const { data: service, error, refresh } = await useDetailPage<ServiceDetail>('services')
useUnavailableStatus(error)

usePageSeo({
  title: () => service.value?.seo.title || service.value?.title,
  description: () => service.value?.seo.description || service.value?.short_description,
  image: () => service.value?.seo.image || service.value?.cover_image?.url,
  noindex: () => !!service.value?.is_placeholder,
})

useSchemaOrg([
  {
    '@type': 'Service',
    name: () => service.value?.title,
    description: () => service.value?.short_description,
    serviceType: () => service.value?.title,
    provider: { '@id': `${useRuntimeConfig().public.siteUrl}/#organization` },
    image: () => service.value?.cover_image?.url,
  },
])

const crumbs = computed(() => [
  { label: t('nav.services'), to: '/services' },
  { label: service.value?.title || '' },
])
</script>

<template>
  <div>
    <div v-if="error" class="container-site section">
      <ErrorState @retry="refresh()" />
    </div>

    <template v-else-if="service">
      <PageHero :title="service.title" :lead="service.short_description" :crumbs="crumbs">
        <PlaceholderBadge :show="service.is_placeholder" tone="dark" class="mt-6" />
      </PageHero>

      <section class="section bg-surface">
        <div class="container-site grid gap-16 lg:grid-cols-12">
          <div class="lg:col-span-7">
            <BrandIcon :name="service.icon" :size="48" class="mb-10 text-blue-700" />
            <div class="prose-site">
              <p v-for="(para, i) in service.description" :key="i">{{ para }}</p>
            </div>

            <div v-if="service.scope.length" class="mt-16">
              <h2 class="font-display text-2xl font-semibold text-navy-900">{{ $t('services.included') }}</h2>
              <ul class="mt-8 grid gap-x-10 sm:grid-cols-2">
                <li v-for="item in service.scope" :key="item" class="flex gap-4 border-t border-line py-4 text-ink-soft">
                  <span class="mt-3 h-0.5 w-4 shrink-0 bg-gold-500" aria-hidden="true" />
                  {{ item }}
                </li>
              </ul>
            </div>
          </div>

          <aside class="lg:col-span-5">
            <div class="space-y-6 lg:sticky lg:top-32">
              <figure v-if="service.cover_image" v-reveal="{ image: true }" class="aspect-[4/3] overflow-hidden bg-stone">
                <MediaImage
                  :image="service.cover_image"
                  :alt="service.cover_image.alt"
                  sizes="(min-width: 1024px) 40vw, 100vw"
                  class="size-full object-cover"
                />
              </figure>
              <div class="relative isolate overflow-hidden bg-navy-900 p-8 text-white md:p-10">
                <BrandLines class="absolute inset-0 -z-10 size-full opacity-40" :tower="false" :stars="false" />
                <h2 class="font-display text-2xl font-semibold text-white">{{ $t('services.askTitle') }}</h2>
                <p class="mt-3 text-blue-200">{{ $t('services.askText') }}</p>
                <BaseButton
                  :to="{ path: '/contact', query: { type: 'quote', service: service.slug } }"
                  variant="accent"
                  icon="arrow"
                  class="mt-8 w-full"
                >
                  {{ $t('services.ask') }}
                </BaseButton>
                <a
                  v-if="site?.company.phone"
                  :href="telHref(site.company.phone)"
                  class="mt-5 flex items-center justify-center gap-2 text-sm text-blue-200 hover:text-white"
                  dir="ltr"
                >
                  <BrandIcon name="phone" :size="16" />{{ site.company.phone }}
                </a>
              </div>
            </div>
          </aside>
        </div>
      </section>

      <section v-if="service.projects.length" class="section" aria-labelledby="related-projects">
        <div class="container-site">
          <SectionHeader id="related-projects" :title="$t('services.related')" />
          <ul class="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            <li v-for="project in service.projects" :key="project.id" v-reveal="{ image: true }">
              <ProjectCard :project="project" />
            </li>
          </ul>
        </div>
      </section>

      <section v-if="service.other_services.length" class="section border-t border-line" aria-labelledby="other-services">
        <div class="container-site">
          <SectionHeader id="other-services" :title="$t('services.other')">
            <template #aside>
              <BaseButton to="/services" variant="text" icon="arrow" class="mt-2">{{ $t('common.allServices') }}</BaseButton>
            </template>
          </SectionHeader>
          <ul class="grid gap-px border border-line bg-line sm:grid-cols-2 lg:grid-cols-4">
            <li v-for="other in service.other_services" :key="other.id">
              <ServiceCard :service="other" />
            </li>
          </ul>
        </div>
      </section>
    </template>
  </div>
</template>
