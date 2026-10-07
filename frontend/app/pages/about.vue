<script setup lang="ts">
import type { AboutPayload } from '~/types/api'

const { t, locale } = useI18n()
const { data, error, refresh } = await useApi<AboutPayload>('/company/')
useUnavailableStatus(error)

usePageSeo({ page: 'about', title: () => t('about.seoTitle'), description: () => data.value?.about[0] || t('about.lead') })

useSchemaOrg([defineWebPage({ '@type': 'AboutPage' })])

const commitments = computed(() =>
  [
    { key: 'quality', icon: 'check', title: t('about.quality'), text: data.value?.quality_statement },
    { key: 'safety', icon: 'helmet', title: t('about.safety'), text: data.value?.safety_statement },
  ].filter((c) => c.text),
)
</script>

<template>
  <div>
    <PageHero :title="$t('about.title')" :lead="$t('about.lead')" :crumbs="[{ label: $t('nav.about') }]">
      <p v-if="data?.founded_year" class="mt-6 font-display text-gold-400">
        {{ $t('about.founded', { year: data.founded_year }) }}
      </p>
    </PageHero>

    <div v-if="error" class="container-site section">
      <ErrorState @retry="refresh()" />
    </div>

    <template v-else-if="data">
      <!-- Story -->
      <section class="section bg-surface" aria-labelledby="story-title">
        <div class="container-site grid gap-12 lg:grid-cols-12">
          <div class="lg:col-span-4">
            <span class="mb-6 block h-0.5 w-12 bg-gold-500" aria-hidden="true" />
            <h2 id="story-title" class="font-display text-3xl font-semibold text-navy-900 md:text-4xl">{{ $t('about.story') }}</h2>
            <PlaceholderBadge :show="data.is_placeholder" class="mt-6" />
          </div>
          <div class="lg:col-span-8">
            <div class="prose-site">
              <p v-for="(para, i) in data.about" :key="i" :class="i === 0 && 'font-display text-xl font-light text-ink md:text-2xl'">
                {{ para }}
              </p>
            </div>
            <figure v-if="data.image" v-reveal="{ image: true }" class="mt-12 aspect-[16/9] overflow-hidden bg-stone">
              <MediaImage :image="data.image" :alt="data.image.alt" sizes="(min-width: 1024px) 65vw, 100vw" class="size-full object-cover" />
            </figure>
          </div>
        </div>
      </section>

      <!-- Mission & vision -->
      <section v-if="data.mission || data.vision" class="relative isolate overflow-hidden bg-navy-900 text-white">
        <BrandLines class="absolute inset-0 -z-10 size-full opacity-30" :tower="false" />
        <div class="container-site grid md:grid-cols-2">
          <div
            v-for="(block, i) in [
              { title: $t('about.mission'), text: data.mission },
              { title: $t('about.vision'), text: data.vision },
            ].filter((b) => b.text)"
            :key="block.title"
            v-reveal="{ delay: i * 100 }"
            :class="['py-16 md:py-24', i === 0 ? 'md:pe-12' : 'border-t border-white/15 md:border-t-0 md:border-s md:ps-12']"
          >
            <h2 class="font-display text-sm font-medium text-gold-400">{{ block.title }}</h2>
            <p class="mt-6 font-display text-2xl leading-relaxed font-light text-white md:text-3xl md:leading-relaxed">
              {{ block.text }}
            </p>
          </div>
        </div>
      </section>

      <!-- Values -->
      <section v-if="data.values.length" class="section" aria-labelledby="values-title">
        <div class="container-site">
          <SectionHeader id="values-title" :title="$t('about.values')" />
          <ul class="grid gap-x-10 sm:grid-cols-2 lg:grid-cols-5">
            <li v-for="(v, i) in data.values" :key="v.id" v-reveal="{ delay: i * 70 }" class="border-t-2 border-navy-900 pt-6 pb-8">
              <BrandIcon :name="v.icon" :size="32" class="text-blue-700" />
              <h3 class="mt-6 font-display text-lg font-medium text-navy-900">{{ v.title }}</h3>
              <p v-if="v.description" class="mt-2 text-sm text-muted">{{ v.description }}</p>
              <PlaceholderBadge :show="v.is_placeholder" class="mt-3" />
            </li>
          </ul>
        </div>
      </section>

      <!-- Quality & safety -->
      <section v-if="commitments.length" class="section pt-0!">
        <div class="container-site">
          <div class="grid gap-px border border-line bg-line md:grid-cols-2">
            <div v-for="c in commitments" :key="c.key" class="bg-surface p-8 md:p-12">
              <BrandIcon :name="c.icon" :size="36" class="text-gold-500" />
              <h2 class="mt-6 font-display text-2xl font-semibold text-navy-900">{{ c.title }}</h2>
              <p class="mt-4 text-ink-soft">{{ c.text }}</p>
            </div>
          </div>
        </div>
      </section>

      <!-- Figures -->
      <section v-if="data.statistics.length" class="border-y border-line bg-surface py-16">
        <h2 class="sr-only">{{ $t('home.stats.title') }}</h2>
        <ul class="container-site grid grid-cols-2 gap-x-8 gap-y-12 lg:grid-cols-4">
          <li v-for="s in data.statistics" :key="s.id"><StatItem :stat="s" /></li>
        </ul>
      </section>

      <!-- Team -->
      <section class="section" aria-labelledby="team-title">
        <div class="container-site">
          <SectionHeader id="team-title" :title="$t('about.team')" />
          <EmptyState v-if="!data.team.length" :text="$t('about.teamEmpty')" />
          <ul v-else class="grid gap-x-6 gap-y-12 sm:grid-cols-2 lg:grid-cols-4">
            <li v-for="m in data.team" :key="m.id" v-reveal>
              <div class="aspect-[4/5] overflow-hidden bg-stone">
                <MediaImage v-if="m.photo" :image="m.photo" :alt="m.name" sizes="(min-width: 1024px) 25vw, (min-width: 640px) 50vw, 100vw" class="size-full object-cover" />
                <div v-else class="flex size-full items-center justify-center text-blue-200"><BrandIcon name="users" :size="56" /></div>
              </div>
              <h3 class="mt-5 font-display text-lg font-medium text-navy-900">{{ m.name }}</h3>
              <p class="text-sm text-muted">{{ m.position }}</p>
              <PlaceholderBadge :show="m.is_placeholder" class="mt-2" />
            </li>
          </ul>
        </div>
      </section>

      <!-- Certifications -->
      <section class="section border-t border-line bg-surface" aria-labelledby="certs-title">
        <div class="container-site">
          <SectionHeader id="certs-title" :title="$t('about.certifications')" />
          <EmptyState v-if="!data.certifications.length" :text="$t('about.certificationsEmpty')" />
          <ul v-else class="grid gap-px border border-line bg-line sm:grid-cols-2 lg:grid-cols-3">
            <li v-for="c in data.certifications" :key="c.id" class="flex gap-5 bg-surface p-6">
              <MediaImage v-if="c.image" :image="c.image" :alt="c.name" width="72" height="72" class="size-18 shrink-0 object-contain" />
              <BrandIcon v-else name="shield" :size="36" class="shrink-0 text-gold-500" />
              <div>
                <h3 class="font-display font-medium text-navy-900">{{ c.name }}</h3>
                <p v-if="c.issuer" class="text-sm text-muted">{{ c.issuer }}</p>
                <p v-if="c.valid_until" class="mt-1 text-xs text-muted">
                  {{ $t('about.validUntil', { date: formatMonthYear(c.valid_until, locale) }) }}
                </p>
                <PlaceholderBadge :show="c.is_placeholder" class="mt-2" />
              </div>
            </li>
          </ul>
        </div>
      </section>
    </template>

    <CtaSection />
  </div>
</template>
