<script setup lang="ts">
/**
 * The brand's signature motif, derived from the logo: three sweeping lines
 * rising toward a tower, with the gold line and tower bars as the accent and
 * a scatter of four-point stars from the logo's galaxy.
 *
 * `draw` animates the lines being drawn once on load (the site's single
 * orchestrated motion moment). Mirrored in RTL so the tower always sits at
 * the end of the reading direction, away from the text.
 */
const props = withDefaults(defineProps<{ draw?: boolean; drawOnView?: boolean; tower?: boolean; stars?: boolean }>(), {
  draw: false,
  drawOnView: false,
  tower: true,
  stars: true,
})

// drawOnView: if the motif starts below the fold, hide the lines and draw them
// (converging on the tower) when it scrolls into view. Visible by default.
const root = ref<SVGSVGElement | null>(null)
const phase = ref<'idle' | 'armed' | 'drawing'>('idle')
onMounted(() => {
  const el = root.value
  if (!props.drawOnView || !el || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  if (el.getBoundingClientRect().top < window.innerHeight * 0.85) return
  phase.value = 'armed'
  const io = new IntersectionObserver(
    ([e]) => {
      if (!e?.isIntersecting) return
      phase.value = 'drawing'
      io.disconnect()
    },
    { threshold: 0.35 },
  )
  io.observe(el)
  onBeforeUnmount(() => io.disconnect())
})

// Unique gradient ids so the motif can appear more than once per page.
const uid = useId()
const LINES = [
  { color: 'var(--color-blue-700)', width: 22, d: 'M-60 940C380 860 900 640 1380 40', delay: '0s' },
  { color: 'var(--color-blue-500)', width: 12, d: 'M40 960C520 880 1010 690 1460 120', delay: '0.12s' },
  { color: 'var(--color-gold-400)', width: 5, d: 'M220 980C680 900 1110 760 1500 260', delay: '0.24s' },
]

// [x, y, size, colour]
const STARS: [number, number, number, 'gold' | 'blue'][] = [
  [980, 120, 16, 'gold'],
  [1050, 230, 9, 'blue'],
  [905, 300, 7, 'gold'],
  [1390, 330, 10, 'gold'],
  [1210, 70, 7, 'blue'],
  [820, 180, 5, 'blue'],
  [1360, 520, 6, 'blue'],
]
const star = (x: number, y: number, s: number) =>
  `M${x} ${y - s}Q${x} ${y} ${x + s} ${y}Q${x} ${y} ${x} ${y + s}Q${x} ${y} ${x - s} ${y}Q${x} ${y} ${x} ${y - s}Z`
</script>

<template>
  <svg
    class="brand-lines pointer-events-none rtl:-scale-x-100"
    ref="root"
    :class="{ 'is-drawing': draw || phase === 'drawing', 'is-armed': phase === 'armed' }"
    viewBox="0 0 1440 900"
    preserveAspectRatio="xMidYMid slice"
    aria-hidden="true"
    focusable="false"
  >
    <defs>
      <linearGradient v-for="(line, i) in LINES" :id="`${uid}-l${i}`" :key="i" x1="0" y1="1" x2="1" y2="0">
        <stop offset="0" :style="{ stopColor: line.color, stopOpacity: 0 }" />
        <stop offset="0.35" :style="{ stopColor: line.color, stopOpacity: 1 }" />
      </linearGradient>
    </defs>

    <!-- Tower (from the logo's skyscraper): blue outline, gold inner bars -->
    <g v-if="tower" class="bl-tower" fill="none" stroke-linejoin="miter">
      <path pathLength="1" class="bl-path text-blue-500" stroke="currentColor" stroke-width="2"
        d="M1150 900V250l70-110v760" style="--d: 0.5s" />
      <path pathLength="1" class="bl-path text-blue-500" stroke="currentColor" stroke-width="2"
        d="M1220 140l90 120v640" style="--d: 0.65s" />
      <path pathLength="1" class="bl-path text-gold-500" stroke="currentColor" stroke-width="14"
        d="M1192 900V330" style="--d: 0.9s" />
      <path pathLength="1" class="bl-path text-gold-500" stroke="currentColor" stroke-width="10"
        d="M1262 900V360" style="--d: 1s" />
      <path pathLength="1" class="bl-path text-blue-500" stroke="currentColor" stroke-width="1.5" opacity="0.6"
        d="M1110 900V420l40-40" style="--d: 0.75s" />
    </g>

    <!-- The three sweeping lines -->
    <g fill="none" stroke-linecap="round">
      <path
        v-for="(line, i) in LINES"
        :key="i"
        pathLength="1"
        class="bl-path"
        :stroke="`url(#${uid}-l${i})`"
        :stroke-width="line.width"
        :d="line.d"
        :style="{ '--d': line.delay }"
      />
    </g>

    <g v-if="stars" class="bl-stars">
      <path
        v-for="([x, y, s, c], i) in STARS"
        :key="i"
        :d="star(x, y, s)"
        :class="c === 'gold' ? 'fill-gold-400' : 'fill-blue-500'"
        :style="{ '--d': `${1.1 + i * 0.08}s` }"
      />
    </g>
  </svg>
</template>

<style scoped>
.is-armed .bl-path {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
}
.is-armed .bl-stars path {
  opacity: 0;
}
.is-drawing .bl-path {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: bl-draw 1.6s var(--ease-out-quart) var(--d, 0s) forwards;
}
.is-drawing .bl-stars path {
  opacity: 0;
  animation: bl-twinkle 0.8s ease-out var(--d, 1s) forwards;
}
@keyframes bl-draw {
  to {
    stroke-dashoffset: 0;
  }
}
@keyframes bl-twinkle {
  to {
    opacity: 1;
  }
}
@media (prefers-reduced-motion: reduce) {
  .is-drawing .bl-path {
    stroke-dashoffset: 0;
    animation: none;
  }
  .is-drawing .bl-stars path {
    opacity: 1;
    animation: none;
  }
}
</style>
