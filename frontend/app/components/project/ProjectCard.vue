<script setup lang="ts">
import type { ProjectSummary } from '~/types/api'

/**
 * Portfolio tile: full-bleed cover with the facts laid over a navy fade.
 * `size` changes proportions and type scale so editorial grids can mix
 * a dominant project with supporting ones.
 */
const props = withDefaults(
  defineProps<{
    project: ProjectSummary
    size?: 'feature' | 'wide' | 'standard'
    headingLevel?: 'h2' | 'h3'
    sizes?: string
    eager?: boolean
    /** Image drifts slightly against the scroll (used in the home showcase) */
    parallax?: boolean
  }>(),
  { size: 'standard', headingLevel: 'h3', sizes: '(min-width: 1024px) 40vw, (min-width: 768px) 50vw, 100vw' },
)
const { t } = useI18n()

const meta = computed(() =>
  [props.project.category?.title, props.project.location].filter(Boolean) as string[],
)
const statusLabel = computed(() =>
  props.project.status !== 'completed' ? t(`projects.statuses.${props.project.status}`) : '',
)
</script>

<template>
  <article
    :class="[
      'project-card group relative isolate flex h-full overflow-hidden bg-navy-900',
      { feature: 'min-h-[26rem] lg:min-h-[40rem]', wide: 'min-h-[22rem] lg:min-h-[24rem]', standard: 'min-h-[22rem]' }[size],
    ]"
  >
    <div
      v-if="project.cover_image"
      class="absolute inset-0 -z-10 overflow-hidden transition-transform duration-[1.4s] ease-out-quart group-hover:scale-[1.04]"
    >
      <MediaImage
        v-parallax="parallax ? 0.06 : 0"
        :image="project.cover_image"
        :alt="project.cover_image.alt || project.title"
        :sizes="sizes"
        :eager="eager"
        class="size-full object-cover"
      />
    </div>
    <div v-else class="absolute inset-0 -z-10 overflow-hidden" aria-hidden="true">
      <BrandLines class="size-full opacity-60" :stars="false" />
    </div>
    <div class="absolute inset-0 -z-10 bg-gradient-to-t from-navy-950/95 via-navy-950/30 to-transparent" aria-hidden="true" />

    <div class="flex w-full flex-col justify-between p-6 md:p-8">
      <div class="flex flex-wrap items-start justify-between gap-2">
        <span
          v-if="statusLabel"
          class="rounded-xs bg-gold-400 px-2.5 py-1 font-display text-xs font-medium text-navy-950"
        >
          {{ statusLabel }}
        </span>
        <PlaceholderBadge :show="project.is_placeholder" tone="dark" class="ms-auto bg-navy-950/60" />
      </div>

      <div>
        <p v-if="meta.length" class="mb-3 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-blue-200">
          <template v-for="(m, i) in meta" :key="m">
            <span v-if="i" class="h-3 w-px bg-blue-200/50" aria-hidden="true" />
            <span>{{ m }}</span>
          </template>
        </p>
        <component
          :is="headingLevel"
          :class="[
            'font-display font-medium text-white',
            size === 'feature' ? 'text-2xl md:text-3xl' : 'text-xl md:text-2xl',
          ]"
        >
          <NuxtLinkLocale :to="`/projects/${project.slug}`" class="after:absolute after:inset-0 focus:outline-none">
            {{ project.title }}
          </NuxtLinkLocale>
        </component>
        <p v-if="size === 'feature' && project.summary" class="mt-3 max-w-lg text-blue-200">
          {{ project.summary }}
        </p>
        <span
          class="mt-6 block h-0.5 w-10 bg-gold-400 transition-[width] duration-700 ease-out-quart group-hover:w-24"
          aria-hidden="true"
        />
      </div>
    </div>
  </article>
</template>

<style scoped>
.project-card:has(a:focus-visible) {
  outline: 3px solid var(--color-gold-400);
  outline-offset: 3px;
}
</style>
