/**
 * v-parallax="0.08" — the element drifts against the scroll by a fraction of
 * its distance from the viewport centre. One shared scroll listener and
 * IntersectionObserver keep this cheap; disabled for reduced motion.
 * Elements should be slightly oversized (e.g. scale-110) inside an
 * overflow-hidden frame so no edge is ever exposed.
 */
import type { Directive } from 'vue'

export default defineNuxtPlugin((nuxtApp) => {
  const active = new Map<HTMLElement, number>()
  let raf = 0
  let io: IntersectionObserver | null = null
  let listening = false

  const update = () => {
    const vh = window.innerHeight
    for (const [el, speed] of active) {
      const r = el.getBoundingClientRect()
      const delta = r.top + r.height / 2 - vh / 2
      el.style.transform = `translate3d(0, ${(-delta * speed).toFixed(1)}px, 0) scale(1.12)`
    }
  }
  const onScroll = () => {
    cancelAnimationFrame(raf)
    raf = requestAnimationFrame(update)
  }
  const speeds = new WeakMap<HTMLElement, number>()

  const directive: Directive<HTMLElement, number | undefined> = {
    mounted(el, binding) {
      if (binding.value === 0 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
      speeds.set(el, binding.value ?? 0.08)
      io ??= new IntersectionObserver((entries) => {
        for (const e of entries) {
          const target = e.target as HTMLElement
          if (e.isIntersecting) active.set(target, speeds.get(target) ?? 0.08)
          else active.delete(target)
        }
        onScroll()
      })
      io.observe(el)
      if (!listening) {
        window.addEventListener('scroll', onScroll, { passive: true })
        listening = true
      }
    },
    unmounted(el) {
      io?.unobserve(el)
      active.delete(el)
    },
  }

  nuxtApp.vueApp.directive('parallax', directive)
})
