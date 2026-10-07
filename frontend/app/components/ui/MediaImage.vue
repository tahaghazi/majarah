<script setup lang="ts">
import type { ApiImage } from '~/types/api'

/**
 * Responsive image for CMS media. Django generates WebP renditions on upload
 * and the API lists them in `image.srcset`; the browser picks the smallest
 * file that satisfies `sizes`. Intrinsic width/height reserve space (no CLS).
 *
 * `sizes` is a standard HTML sizes attribute, e.g.
 * "(min-width: 1024px) 40vw, (min-width: 768px) 50vw, 100vw".
 */
const props = withDefaults(
  defineProps<{
    image: ApiImage
    alt?: string
    sizes?: string
    eager?: boolean
    /** Upper bound for the fallback `src` when srcset is unsupported. */
    fallbackWidth?: number
    /** Add a <link rel="preload"> so the LCP image starts downloading with the HTML. */
    preload?: boolean
  }>(),
  { sizes: '100vw', eager: false, fallbackWidth: 1440, preload: false },
)

const srcset = computed(() => props.image.srcset?.map((s) => `${s.url} ${s.width}w`).join(', ') || undefined)
const src = computed(() => {
  const candidates = props.image.srcset || []
  const fit = [...candidates].reverse().find((s) => s.width <= props.fallbackWidth)
  return fit?.url || candidates[0]?.url || props.image.url
})

if (props.preload) {
  useHead({
    link: [
      {
        rel: 'preload',
        as: 'image',
        href: src.value,
        imagesrcset: srcset.value,
        imagesizes: srcset.value ? props.sizes : undefined,
        fetchpriority: 'high',
      },
    ],
  })
}
</script>

<template>
  <img
    :src="src"
    :srcset="srcset"
    :sizes="srcset ? sizes : undefined"
    :width="image.width || undefined"
    :height="image.height || undefined"
    :alt="alt ?? image.alt"
    :loading="eager ? 'eager' : 'lazy'"
    :fetchpriority="eager ? 'high' : undefined"
    decoding="async"
  />
</template>
