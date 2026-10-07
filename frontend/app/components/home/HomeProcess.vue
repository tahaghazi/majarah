<script setup lang="ts">
import type { ProcessStep } from '~/types/api'

/**
 * How we work: the delivery process is a real sequence, so it is numbered.
 * One line connects the steps and draws itself as the page scrolls (in the
 * reading direction on desktop, top to bottom on smaller screens); each step
 * lights up when the line reaches it, and the final one turns gold at handover.
 * Fully drawn without JavaScript and for reduced-motion users.
 */
const props = defineProps<{ steps: ProcessStep[] }>()

const list = ref<HTMLElement | null>(null)
const progress = ref(1)
const lit = (i: number) => progress.value >= (i + 0.35) / props.steps.length

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const desktop = window.matchMedia('(min-width: 1024px)')
  let raf = 0
  const update = () => {
    const el = list.value
    if (!el) return
    const r = el.getBoundingClientRect()
    const vh = window.innerHeight
    const p = desktop.matches ? (vh * 0.85 - r.top) / (vh * 0.55) : (vh * 0.7 - r.top) / r.height
    progress.value = Math.min(1, Math.max(0, p))
  }
  const onScroll = () => {
    cancelAnimationFrame(raf)
    raf = requestAnimationFrame(update)
  }
  update()
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('resize', onScroll)
  onBeforeUnmount(() => {
    window.removeEventListener('scroll', onScroll)
    window.removeEventListener('resize', onScroll)
    cancelAnimationFrame(raf)
  })
})
</script>

<template>
  <section class="section bg-paper" aria-labelledby="process-title">
    <div class="container-site">
      <SectionHeader id="process-title" align="split" :title="$t('home.process.title')" :lead="$t('home.process.lead')" />

      <div ref="list" class="relative" :style="{ '--p': progress }">
        <div class="track" aria-hidden="true"><span class="track-fill" /></div>
        <ol class="grid gap-y-12 ps-12 lg:grid-cols-6 lg:gap-x-8 lg:ps-0">
        <li v-for="(step, i) in steps" :key="step.id" :class="['step relative lg:pt-16', { 'is-lit': lit(i) }]">
          <span class="dot" aria-hidden="true" />
          <span class="num font-display text-5xl leading-none font-semibold" aria-hidden="true">{{ stepNumber(i) }}</span>
          <h3 class="mt-4 font-display text-lg font-medium text-navy-900">
            <span class="sr-only">{{ stepNumber(i) }}.</span>
            {{ step.title }}
          </h3>
          <p v-if="step.description" class="mt-2 text-sm text-muted">{{ step.description }}</p>
          <PlaceholderBadge :show="step.is_placeholder" class="mt-3" />
        </li>
        </ol>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* The track (faint) and its fill (blue → gold), vertical on small screens */
.track {
  position: absolute;
  inset-block: 0.5rem;
  inset-inline-start: 0.85rem;
  width: 2px;
  background: var(--color-line);
}
.track-fill {
  position: absolute;
  inset: 0;
  background: linear-gradient(to bottom, var(--color-blue-700), var(--color-blue-500) 75%, var(--color-gold-500));
  transform: scaleY(var(--p));
  transform-origin: top;
}
.dot {
  position: absolute;
  inset-inline-start: -2.6rem;
  top: 0.55rem;
  width: 0.95rem;
  height: 0.95rem;
  border-radius: 999px;
  background: var(--color-paper);
  border: 2px solid var(--color-line);
  transition:
    border-color 0.4s ease,
    background-color 0.4s ease,
    box-shadow 0.4s ease;
}
.num {
  color: transparent;
  -webkit-text-stroke: 1.25px var(--color-line);
  transition: -webkit-text-stroke-color 0.4s ease, color 0.4s ease;
}
.step.is-lit .dot {
  border-color: var(--color-blue-700);
  background: var(--color-blue-700);
  box-shadow: 0 0 0 6px rgb(29 85 146 / 0.12);
}
.step.is-lit .num {
  -webkit-text-stroke-color: var(--color-blue-700);
}
.step:last-child.is-lit .dot {
  border-color: var(--color-gold-500);
  background: var(--color-gold-500);
  box-shadow: 0 0 0 6px rgb(184 146 62 / 0.18);
}
.step:last-child.is-lit .num {
  /* Deeper gold keeps the large numeral above 3:1 on the light background */
  color: var(--color-gold-600);
  -webkit-text-stroke-color: var(--color-gold-600);
}

@media (min-width: 1024px) {
  .track {
    inset-block: auto;
    top: 0.45rem;
    inset-inline: 0;
    width: auto;
    height: 2px;
  }
  .track-fill {
    background: linear-gradient(to var(--to, right), var(--color-blue-700), var(--color-blue-500) 75%, var(--color-gold-500));
    transform: scaleX(var(--p));
    transform-origin: var(--origin, left);
  }
  [dir='rtl'] .track-fill {
    --to: left;
    --origin: right;
  }
  .dot {
    inset-inline-start: 0;
    top: 0;
  }
}
</style>
