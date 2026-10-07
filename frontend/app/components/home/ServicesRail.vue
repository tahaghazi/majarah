<script setup lang="ts">
import type { ServiceSummary } from '~/types/api'

/**
 * Services as a row of drawing sheets.
 * - Desktop (motion allowed): the section pins and the row slides sideways as
 *   the page scrolls, in the reading direction. Keyboard focus scrolls the
 *   page so the focused sheet is always in view.
 * - Phones, tablets and reduced motion: a native swipeable row / grid.
 */
const props = defineProps<{ services: ServiceSummary[] }>()
const { locale } = useI18n()

const section = ref<HTMLElement | null>(null)
const viewport = ref<HTMLElement | null>(null)
const track = ref<HTMLElement | null>(null)
const pinned = ref(false)
const height = ref<string | undefined>()
const offset = ref(0)

onMounted(() => {
  const mqDesktop = window.matchMedia('(min-width: 1024px)')
  const mqMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
  let distance = 0
  let raf = 0

  const measure = () => {
    pinned.value = mqDesktop.matches && !mqMotion.matches && props.services.length > 3
    if (!pinned.value || !track.value || !viewport.value) {
      height.value = undefined
      offset.value = 0
      return
    }
    distance = Math.max(0, track.value.scrollWidth - viewport.value.clientWidth)
    height.value = `${window.innerHeight + distance}px`
    update()
  }
  const update = () => {
    if (!pinned.value || !section.value) return
    const r = section.value.getBoundingClientRect()
    const p = Math.min(1, Math.max(0, -r.top / Math.max(1, distance)))
    offset.value = p * distance * (locale.value === 'ar' ? 1 : -1)
  }
  const onScroll = () => {
    cancelAnimationFrame(raf)
    raf = requestAnimationFrame(update)
  }
  // Keep keyboard users oriented: focusing an off-screen sheet scrolls it into view.
  const onFocus = (e: FocusEvent) => {
    if (!pinned.value || !section.value || !track.value) return
    const card = (e.target as HTMLElement).closest<HTMLElement>('[data-sheet]')
    if (!card) return
    const rtl = locale.value === 'ar'
    const cardStart = rtl
      ? track.value.getBoundingClientRect().right - card.getBoundingClientRect().right
      : card.getBoundingClientRect().left - track.value.getBoundingClientRect().left
    const want = Math.min(distance, Math.max(0, cardStart - 48))
    window.scrollTo({ top: window.scrollY + section.value.getBoundingClientRect().top + want, behavior: 'auto' })
  }

  measure()
  nextTick(measure)
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('resize', measure)
  mqDesktop.addEventListener('change', measure)
  track.value?.addEventListener('focusin', onFocus)
  onBeforeUnmount(() => {
    window.removeEventListener('scroll', onScroll)
    window.removeEventListener('resize', measure)
    mqDesktop.removeEventListener('change', measure)
    track.value?.removeEventListener('focusin', onFocus)
    cancelAnimationFrame(raf)
  })
})
</script>

<template>
  <section ref="section" class="relative bg-surface" :style="{ height }" aria-labelledby="services-title">
    <div :class="pinned ? 'sticky top-0 flex h-svh flex-col justify-center overflow-hidden' : 'section'">
      <div class="container-site" :class="pinned ? 'pt-header' : ''">
        <SectionHeader id="services-title" align="split" :title="$t('home.services.title')" :lead="$t('home.services.lead')">
          <template #aside>
            <BaseButton to="/services" variant="text" icon="arrow" class="mt-4">{{ $t('common.allServices') }}</BaseButton>
          </template>
        </SectionHeader>
      </div>

      <EmptyState v-if="!services.length" class="container-site" :text="$t('services.empty')" />
      <div
        v-else
        ref="viewport"
        :class="[
          'rail-viewport',
          pinned ? 'overflow-visible' : 'overflow-x-auto snap-x snap-mandatory lg:overflow-visible',
        ]"
      >
        <ul
          ref="track"
          class="rail-track flex gap-5 px-(--spacing-gutter) pb-4 lg:gap-6"
          :class="{ 'lg:mx-auto lg:grid lg:max-w-(--container-site) lg:grid-cols-3': !pinned }"
          :style="pinned ? { transform: `translate3d(${offset}px,0,0)` } : undefined"
        >
          <li
            v-for="(service, i) in services"
            :key="service.id"
            v-reveal="{ delay: Math.min(i, 3) * 90 }"
            data-sheet
            :class="[
              'shrink-0 snap-start',
              pinned ? 'h-[min(35rem,64svh)] w-[min(25rem,34vw)]' : 'w-[82vw] sm:w-[22rem] lg:w-auto',
            ]"
          >
            <ServiceSheet :service="service" :fill="pinned" />
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>

<style scoped>
.rail-viewport {
  scrollbar-width: none;
}
.rail-viewport::-webkit-scrollbar {
  display: none;
}
.rail-track {
  will-change: transform;
}
</style>
