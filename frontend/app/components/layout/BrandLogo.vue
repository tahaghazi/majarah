<script setup lang="ts">
import markReversedSvg from '~/assets/brand/logo-mark-reversed.svg?raw'

/**
 * Logo lockups built from the vectorised artwork (brand/trace_mark.py).
 *
 * tone="dark"   → reversed colours for dark backgrounds (header, footer)
 * tone="light"  → original colours for light backgrounds
 * stacked       → mark above the wordmark
 * animate       → the mark assembles once per visit: lines sweep in along the
 *                 logo's diagonal, the gold rises, stars light up. The mark is
 *                 inlined so its layers (#mj-navy, #mj-gold, #mj-spark) can move.
 *                 The "play once" decision is made by an inline head script in
 *                 app.vue before first paint, so there is no flash.
 */
const props = withDefaults(
  defineProps<{ tone?: 'dark' | 'light'; stacked?: boolean; animate?: boolean; link?: boolean }>(),
  { tone: 'dark', stacked: false, animate: false, link: true },
)

const linkTag = props.link ? resolveComponent('NuxtLinkLocale') : 'div'
const suffix = computed(() => (props.tone === 'dark' ? '-reversed' : ''))
const inlineMark = computed(() => props.animate && props.tone === 'dark')
</script>

<template>
  <component
    :is="linkTag"
    v-bind="link ? { to: '/' } : {}"
    :class="[
      'brand-logo inline-flex items-center rounded-xs',
      stacked ? 'flex-col gap-4' : 'gap-3 md:gap-4',
      { 'brand-logo--animate': inlineMark },
    ]"
    :aria-label="link ? $t('brand.name') : undefined"
  >
    <!-- eslint-disable-next-line vue/no-v-html -->
    <span v-if="inlineMark" class="brand-mark block" aria-hidden="true" v-html="markReversedSvg" />
    <img
      v-else
      :src="`/brand/logo-mark${suffix}.svg`"
      alt=""
      width="412"
      height="414"
      class="brand-mark"
    />
    <img
      :src="`/brand/logo-wordmark${suffix}.svg`"
      :alt="$t('brand.logoAlt')"
      width="880"
      height="140"
      class="brand-wordmark"
    />
  </component>
</template>

<style scoped>
.brand-mark {
  height: var(--mark-h, 2.75rem);
  width: auto;
  aspect-ratio: 412 / 414;
  flex: none;
}
.brand-mark :deep(svg) {
  width: 100%;
  height: 100%;
  overflow: visible;
}
.brand-wordmark {
  height: var(--wordmark-h, 1.85rem);
  width: auto;
  transition: height 0.35s var(--ease-out-quart);
}
.brand-mark {
  transition: height 0.35s var(--ease-out-quart);
}

/* ---- One-time entrance (html.mj-intro is set by the head script) ---- */
html.mj-intro .brand-logo--animate :deep(#mj-navy) {
  animation: mj-sweep 1.4s var(--ease-in-out) 0.15s both;
}
html.mj-intro .brand-logo--animate :deep(#mj-gold) {
  animation: mj-rise 1.1s var(--ease-out-quart) 0.75s both;
}
html.mj-intro .brand-logo--animate :deep(#mj-spark path) {
  transform-box: fill-box;
  transform-origin: center;
  animation: mj-twinkle 0.9s var(--ease-out-quart) both;
}
html.mj-intro .brand-logo--animate :deep(#mj-spark path:nth-child(3n)) {
  animation-delay: 1.2s;
}
html.mj-intro .brand-logo--animate :deep(#mj-spark path:nth-child(3n + 1)) {
  animation-delay: 1.4s;
}
html.mj-intro .brand-logo--animate :deep(#mj-spark path:nth-child(3n + 2)) {
  animation-delay: 1.6s;
}
html.mj-intro .brand-logo--animate .brand-wordmark {
  animation: mj-word 1s var(--ease-out-quart) 0.9s both;
}

/* Navy shapes open from the bottom-left corner toward the top-right, like the logo's lines */
@keyframes mj-sweep {
  from {
    clip-path: polygon(0 100%, 0 100%, 0 100%, 0 100%);
  }
  to {
    clip-path: polygon(0 -60%, 160% -60%, 100% 100%, 0 100%);
  }
}
@keyframes mj-rise {
  from {
    clip-path: inset(100% 0 0 0);
    transform: translateY(6%);
  }
  to {
    clip-path: inset(0 0 0 0);
    transform: none;
  }
}
@keyframes mj-twinkle {
  0% {
    opacity: 0;
    transform: scale(0.2) rotate(-45deg);
  }
  60% {
    opacity: 1;
    transform: scale(1.35) rotate(0);
  }
  100% {
    opacity: 1;
    transform: scale(1);
  }
}
@keyframes mj-word {
  from {
    opacity: 0;
    transform: translateX(var(--word-from, -12px));
    filter: blur(4px);
  }
  to {
    opacity: 1;
    transform: none;
    filter: none;
  }
}
/* The wordmark slides out from the mark: leftwards in Arabic, rightwards in English */
[dir='rtl'] .brand-wordmark {
  --word-from: 12px;
}

@media (prefers-reduced-motion: reduce) {
  html.mj-intro .brand-logo--animate :deep(*),
  html.mj-intro .brand-logo--animate .brand-wordmark {
    animation: none !important;
  }
}
</style>
