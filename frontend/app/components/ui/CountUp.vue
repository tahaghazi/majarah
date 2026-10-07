<script setup lang="ts">
/**
 * A number that rolls up to its value the first time it scrolls into view.
 * The final value is server-rendered (no JS, crawlers, reduced motion), and
 * only figures that start off-screen animate, so nothing on screen ever jumps.
 */
const props = withDefaults(defineProps<{ value: number; duration?: number }>(), { duration: 1600 })
const { locale } = useI18n()

const el = ref<HTMLElement | null>(null)
const shown = ref(props.value)

onMounted(() => {
  const node = el.value
  if (!node || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  if (node.getBoundingClientRect().top < window.innerHeight) return
  shown.value = 0
  const io = new IntersectionObserver(([e]) => {
    if (!e?.isIntersecting) return
    io.disconnect()
    const start = performance.now()
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / props.duration)
      shown.value = Math.round(props.value * (1 - Math.pow(1 - t, 4)))
      if (t < 1) requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  }, { threshold: 0.6 })
  io.observe(node)
  onBeforeUnmount(() => io.disconnect())
})
</script>

<template>
  <span ref="el">{{ formatNumber(shown, locale) }}</span>
</template>
