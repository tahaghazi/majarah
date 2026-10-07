<script setup lang="ts">
/**
 * One large sentence that fills from muted to full ink as it scrolls through
 * the viewport, word by word in reading order (right to left in Arabic).
 * Fully lit without JavaScript and for reduced-motion users.
 */
const props = defineProps<{ text: string; description?: string; isPlaceholder?: boolean }>()

const words = computed(() => props.text.split(/\s+/).filter(Boolean))
const root = ref<HTMLElement | null>(null)
const progress = ref(1)

onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  let raf = 0
  const update = () => {
    const el = root.value
    if (!el) return
    const r = el.getBoundingClientRect()
    const vh = window.innerHeight
    // 0 when the block's top enters the lower fifth of the screen, 1 when its bottom passes the middle
    const p = (vh * 0.85 - r.top) / (r.height + vh * 0.35)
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
  <section id="after-hero" class="blueprint-light section" aria-labelledby="statement-title">
    <div class="container-site">
      <div class="grid gap-10 lg:grid-cols-12">
        <div class="lg:col-span-3">
          <span class="mb-5 block h-0.5 w-12 bg-gold-500" aria-hidden="true" />
          <h2 id="statement-title" class="font-display text-sm font-medium text-blue-700">{{ $t('home.statement.label') }}</h2>
          <PlaceholderBadge :show="isPlaceholder" class="mt-4" />
        </div>
        <div class="lg:col-span-9">
          <p
            ref="root"
            class="statement font-display text-[clamp(1.6rem,1rem+2.4vw,3rem)] leading-[1.35] font-light text-navy-900"
            :style="{ '--p': progress, '--n': words.length }"
          >
            <template v-for="(w, i) in words" :key="i">
              <span class="statement-word" :style="{ '--i': i }">{{ w }}</span>{{ ' ' }}
            </template>
          </p>
          <div class="mt-12 grid gap-8 border-t border-line pt-8 md:grid-cols-[1fr_auto] md:items-end">
            <p v-if="description" class="max-w-2xl text-lg text-muted">{{ description }}</p>
            <BaseButton to="/about" variant="text" icon="arrow">{{ $t('home.intro.cta') }}</BaseButton>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* Words shift from a muted slate (still ≥ 4.5:1 on paper) to full navy as they are "reached". */
.statement-word {
  --f: clamp(0, calc((var(--p) * (var(--n) + 4) - var(--i)) / 4), 1);
  color: color-mix(in oklab, var(--color-navy-900) calc(var(--f) * 100%), #66728c);
  transition: color 0.2s linear;
}
</style>
