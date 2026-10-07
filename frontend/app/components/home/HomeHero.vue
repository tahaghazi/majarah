<script setup lang="ts">
import type { NavItem, SiteSettings } from '~/types/api'

/**
 * Landing hero. Background mode comes from Website settings:
 *   illustration → the animated night-sky scene (default)
 *   photo/video  → the media sits behind the animated lines and stars
 * The headline is real text from the first byte; only its appearance animates.
 */
const props = defineProps<{ settings?: SiteSettings | null; services?: NavItem[] }>()
const { t, locale } = useI18n()

const eyebrow = computed(() => props.settings?.hero_eyebrow || t('home.hero.eyebrow'))
const title = computed(() => props.settings?.hero_title || t('home.hero.title'))
const subtitle = computed(() => props.settings?.hero_subtitle || t('home.hero.subtitle'))
const words = computed(() => title.value.split(/\s+/).filter(Boolean))
const keywords = computed(() => (props.services || []).slice(0, 3))

const mode = computed(() => {
  const s = props.settings
  if (s?.hero_mode === 'video' && s.hero_video) return 'video'
  if ((s?.hero_mode === 'photo' || s?.hero_mode === 'video') && s.hero_image) return 'photo'
  return 'illustration'
})
const mirrored = computed(() => locale.value !== 'ar')

// Gentle parallax: the scene drifts slower than the page while the hero is visible.
const scene = ref<HTMLElement | null>(null)
onMounted(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  let raf = 0
  const onScroll = () => {
    cancelAnimationFrame(raf)
    raf = requestAnimationFrame(() => {
      const y = window.scrollY
      if (scene.value && y < window.innerHeight * 1.2) scene.value.style.transform = `translate3d(0, ${y * 0.28}px, 0)`
    })
  }
  window.addEventListener('scroll', onScroll, { passive: true })
  onBeforeUnmount(() => {
    window.removeEventListener('scroll', onScroll)
    cancelAnimationFrame(raf)
  })
})
</script>

<template>
  <section class="hero grain relative isolate overflow-hidden bg-navy-950 text-white" aria-labelledby="hero-title">
    <div ref="scene" class="absolute inset-0 -z-10 will-change-transform" aria-hidden="true">
      <template v-if="mode !== 'illustration'">
        <video
          v-if="mode === 'video'"
          class="absolute inset-0 size-full object-cover"
          :src="settings!.hero_video!"
          :poster="settings?.hero_image?.url"
          autoplay
          muted
          loop
          playsinline
          preload="metadata"
        />
        <MediaImage
          v-else
          :image="settings!.hero_image!"
          alt=""
          sizes="100vw"
          eager
          preload
          class="absolute inset-0 size-full object-cover"
        />
        <div class="absolute inset-0 bg-gradient-to-t from-navy-950 via-navy-950/55 to-navy-950/40" />
        <div class="hero-side-shade absolute inset-0" />
      </template>
      <ClientOnly>
        <HeroScene :mirrored="mirrored" :overlay="mode !== 'illustration'" class="absolute inset-0" />
      </ClientOnly>
    </div>

    <div class="container-site pt-header flex min-h-svh flex-col">
      <div class="flex flex-1 items-center py-16 md:py-24">
        <div class="hero-copy max-w-[40rem] max-md:pb-[30vh]">
          <p class="hero-eyebrow mb-7 flex items-center gap-4 font-display text-sm text-gold-400 md:text-base">
            <span class="h-px w-10 bg-gold-400" aria-hidden="true" />
            {{ eyebrow }}
          </p>
          <h1
            id="hero-title"
            class="font-display text-[clamp(2.5rem,1.5rem+4.4vw,5.25rem)] leading-[1.12] font-semibold text-white"
          >
            <template v-for="(w, i) in words" :key="i">
              <span class="hero-word" :style="{ '--i': i }">{{ w }}</span>{{ ' ' }}
            </template>
          </h1>
          <p class="hero-sub mt-7 max-w-xl text-lg leading-relaxed text-blue-200 md:text-xl">{{ subtitle }}</p>
          <div class="hero-ctas mt-10 flex flex-wrap gap-4">
            <BaseButton to="/contact?type=quote" variant="accent" size="lg" icon="arrow">
              {{ $t('home.hero.primary') }}
            </BaseButton>
            <BaseButton to="/projects" variant="outline-light" size="lg">
              {{ $t('home.hero.secondary') }}
            </BaseButton>
          </div>
        </div>
      </div>

      <div class="hero-foot flex items-end justify-between gap-6 border-t border-white/10 py-6">
        <ul v-if="keywords.length" class="hidden flex-wrap gap-x-8 gap-y-2 text-sm text-blue-200 md:flex">
          <li v-for="k in keywords" :key="k.slug" class="flex items-center gap-3">
            <span class="size-1.5 rotate-45 bg-gold-400" aria-hidden="true" />
            <NuxtLinkLocale :to="`/services/${k.slug}`" class="transition-colors hover:text-white">
              {{ k.title }}
            </NuxtLinkLocale>
          </li>
        </ul>
        <a href="#after-hero" class="ms-auto flex items-center gap-3 text-sm text-blue-200 hover:text-white">
          {{ $t('home.hero.scroll') }}
          <span class="scroll-cue-line" aria-hidden="true" />
        </a>
      </div>
    </div>
  </section>
</template>

<style scoped>
/* Before the canvas paints (or without JS) the sky is already there */
.hero {
  background: radial-gradient(70% 80% at 22% 40%, #16407c 0%, #0b1f5c 38%, #050f33 100%);
}
[dir='ltr'] .hero {
  background: radial-gradient(70% 80% at 78% 40%, #16407c 0%, #0b1f5c 38%, #050f33 100%);
}
/* Darken the text side when a photo or video sits behind the copy */
.hero-side-shade {
  background: linear-gradient(to left, rgb(5 15 51 / 0.85), rgb(5 15 51 / 0) 70%);
}
[dir='ltr'] .hero-side-shade {
  background: linear-gradient(to right, rgb(5 15 51 / 0.85), rgb(5 15 51 / 0) 70%);
}

/* Latin headlines run longer than Arabic ones; keep them to about three lines */
html[lang='en'] .hero h1 {
  font-size: clamp(2.3rem, 1.4rem + 3.4vw, 4.4rem);
}

/* One orchestrated entrance, timed against the lines drawing in the scene */
.hero-word {
  display: inline-block;
  animation: word-in 0.9s var(--ease-out-quart) both;
  animation-delay: calc(0.55s + var(--i) * 85ms);
}
.hero-eyebrow,
.hero-sub,
.hero-ctas,
.hero-foot {
  animation: fade-up 0.9s var(--ease-out-quart) both;
}
.hero-eyebrow {
  animation-delay: 0.35s;
}
.hero-sub {
  animation-delay: 1.2s;
}
.hero-ctas {
  animation-delay: 1.4s;
}
.hero-foot {
  animation-delay: 1.8s;
}
@keyframes word-in {
  from {
    opacity: 0;
    transform: translateY(0.35em);
    filter: blur(6px);
  }
}
@keyframes fade-up {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
}

.scroll-cue-line {
  position: relative;
  width: 1px;
  height: 2.5rem;
  overflow: hidden;
  background: rgb(196 214 234 / 0.25);
}
.scroll-cue-line::after {
  content: '';
  position: absolute;
  inset-inline: 0;
  top: -40%;
  height: 40%;
  background: var(--color-gold-400);
  animation: cue 2.4s var(--ease-in-out) 2.4s infinite;
}
@keyframes cue {
  to {
    top: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .hero-word,
  .hero-eyebrow,
  .hero-sub,
  .hero-ctas,
  .hero-foot,
  .scroll-cue-line::after {
    animation: none;
  }
}
</style>
