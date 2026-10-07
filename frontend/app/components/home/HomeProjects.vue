<script setup lang="ts">
import type { ProjectSummary } from '~/types/api'

/**
 * The skyline gallery: one dominant project, two supporting ones beside it,
 * then an offset pair. Images open along the logo's diagonal and drift
 * slightly against the scroll. On desktop a small "View project" label
 * follows the pointer over the tiles.
 */
defineProps<{ projects: ProjectSummary[] }>()

const LAYOUT = [
  { cls: 'lg:col-span-7 lg:row-span-2', size: 'feature', sizes: '(min-width: 1024px) 58vw, 100vw' },
  { cls: 'lg:col-span-5', size: 'standard', sizes: '(min-width: 1024px) 42vw, (min-width: 768px) 50vw, 100vw' },
  { cls: 'lg:col-span-5', size: 'standard', sizes: '(min-width: 1024px) 42vw, (min-width: 768px) 50vw, 100vw' },
  { cls: 'lg:col-span-5', size: 'wide', sizes: '(min-width: 1024px) 42vw, (min-width: 768px) 50vw, 100vw' },
  { cls: 'lg:col-span-7', size: 'wide', sizes: '(min-width: 1024px) 58vw, (min-width: 768px) 50vw, 100vw' },
] as const

const grid = ref<HTMLElement | null>(null)
const cursor = reactive({ x: 0, y: 0, on: false })
let finePointer = false
onMounted(() => {
  finePointer =
    window.matchMedia('(hover: hover) and (pointer: fine)').matches &&
    !window.matchMedia('(prefers-reduced-motion: reduce)').matches
})
function onMove(e: PointerEvent) {
  if (!finePointer || !grid.value) return
  const r = grid.value.getBoundingClientRect()
  cursor.x = e.clientX - r.left
  cursor.y = e.clientY - r.top
  cursor.on = !!(e.target as HTMLElement).closest('.project-card')
}
</script>

<template>
  <section class="grain section relative bg-navy-950 text-white" aria-labelledby="projects-title">
    <div class="container-site">
      <SectionHeader
        id="projects-title"
        tone="dark"
        align="split"
        :title="$t('home.projects.title')"
        :lead="$t('home.projects.lead')"
      >
        <template #aside>
          <BaseButton to="/projects" variant="outline-light" icon="arrow" class="mt-6">
            {{ $t('common.allProjects') }}
          </BaseButton>
        </template>
      </SectionHeader>

      <EmptyState v-if="!projects.length" tone="dark" :text="$t('home.projects.empty')" />
      <div v-else ref="grid" class="relative" @pointermove="onMove" @pointerleave="cursor.on = false">
        <ul class="grid gap-4 md:grid-cols-2 lg:grid-cols-12 lg:gap-5">
          <li
            v-for="(project, i) in projects.slice(0, LAYOUT.length)"
            :key="project.id"
            v-reveal="{ image: true, delay: i * 110 }"
            :class="[LAYOUT[i]!.cls, i === 0 ? 'md:col-span-2' : '']"
          >
            <ProjectCard :project="project" :size="LAYOUT[i]!.size" :sizes="LAYOUT[i]!.sizes" parallax />
          </li>
        </ul>
        <span
          class="view-cursor pointer-events-none absolute top-0 left-0 z-10 hidden rounded-full bg-gold-400 px-4 py-2 font-display text-sm text-navy-950 lg:block"
          :class="{ 'is-on': cursor.on }"
          :style="{ transform: `translate3d(${cursor.x}px, ${cursor.y}px, 0) translate(-50%, -140%)` }"
          aria-hidden="true"
        >
          {{ $t('common.viewProject') }}
        </span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.view-cursor {
  opacity: 0;
  scale: 0.6;
  transition:
    opacity 0.25s ease,
    scale 0.35s var(--ease-out-quart);
}
.view-cursor.is-on {
  opacity: 1;
  scale: 1;
}
</style>
