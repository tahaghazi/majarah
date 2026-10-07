/**
 * v-reveal — adds `is-visible` when an element scrolls into view.
 *
 *   <div v-reveal>…</div>                fade/slide in
 *   <div v-reveal="{ image: true }">     navy curtain image reveal
 *   <div v-reveal="{ delay: 120 }">      staggered
 *
 * Server-rendered markup is untouched (no hydration mismatch, nothing hidden
 * without JavaScript). On mount, only elements still below the fold get the
 * hidden start state, so content already on screen never flickers.
 * Reduced-motion users see everything immediately.
 */
import type { Directive } from 'vue'

interface RevealOptions {
  image?: boolean
  delay?: number
}

export default defineNuxtPlugin((nuxtApp) => {
  let observer: IntersectionObserver | null = null

  const getObserver = () => {
    if (observer || typeof IntersectionObserver === 'undefined') return observer
    observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible')
            observer?.unobserve(entry.target)
          }
        }
      },
      { rootMargin: '0px 0px -8% 0px', threshold: 0.12 },
    )
    return observer
  }

  const directive: Directive<HTMLElement, RevealOptions | undefined> = {
    mounted(el, binding) {
      const io = getObserver()
      if (!io || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
      if (el.getBoundingClientRect().top < window.innerHeight * 0.92) return
      el.classList.add(binding.value?.image ? 'reveal-image' : 'reveal')
      if (binding.value?.delay) el.style.setProperty('--reveal-delay', `${binding.value.delay}ms`)
      io.observe(el)
    },
    unmounted(el) {
      observer?.unobserve(el)
    },
  }

  nuxtApp.vueApp.directive('reveal', directive)
})
