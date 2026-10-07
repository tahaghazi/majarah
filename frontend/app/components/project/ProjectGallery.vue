<script setup lang="ts">
import type { ProjectImage } from '~/types/api'

/**
 * Editorial gallery with an accessible lightbox built on <dialog>
 * (native focus trapping, Esc to close). Arrow keys follow reading direction.
 */
const props = defineProps<{ images: ProjectImage[]; title: string }>()
const { locale } = useI18n()

const dialog = ref<HTMLDialogElement | null>(null)
const current = ref(0)
const active = computed(() => props.images[current.value])

function open(i: number) {
  current.value = i
  dialog.value?.showModal()
}
function close() {
  dialog.value?.close()
}
function step(delta: number) {
  const n = props.images.length
  current.value = (current.value + delta + n) % n
}
function onKey(e: KeyboardEvent) {
  const rtl = locale.value === 'ar'
  if (e.key === 'ArrowRight') step(rtl ? -1 : 1)
  if (e.key === 'ArrowLeft') step(rtl ? 1 : -1)
}

// Layout rhythm: a large lead image, then pairs. A trailing single image
// takes the full width instead of leaving a gap.
const isWide = (i: number) => i % 5 === 0 || (i === props.images.length - 1 && (i % 5 === 1 || i % 5 === 3))
const spanFor = (i: number) => (isWide(i) ? 'md:col-span-2 aspect-[16/9]' : 'aspect-[4/3]')
</script>

<template>
  <div>
    <ul class="grid gap-4 md:grid-cols-2">
      <li v-for="(img, i) in images" :key="img.id" v-reveal="{ image: true }" :class="['relative bg-stone', spanFor(i)]">
        <button
          type="button"
          class="group absolute inset-0 overflow-hidden focus-visible:outline-offset-4"
          :aria-label="$t('projects.openImage', { n: i + 1 })"
          @click="open(i)"
        >
          <MediaImage
            :image="img.image"
            :alt="img.image.alt || img.caption || title"
            :sizes="isWide(i) ? '(min-width: 1024px) 80vw, 100vw' : '(min-width: 1024px) 40vw, (min-width: 768px) 50vw, 100vw'"
            class="size-full object-cover transition-transform duration-[1.2s] ease-out-quart group-hover:scale-[1.03]"
          />
          <span
            class="absolute end-4 top-4 inline-flex size-10 items-center justify-center bg-navy-950/70 text-white opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100"
            aria-hidden="true"
          >
            <BrandIcon name="expand" :size="18" />
          </span>
        </button>
        <p v-if="img.caption" class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-navy-950/80 to-transparent p-4 pt-10 text-sm text-white">
          {{ img.caption }}
        </p>
      </li>
    </ul>

    <dialog
      ref="dialog"
      class="lightbox m-0 h-full max-h-none w-full max-w-none bg-transparent p-0 backdrop:bg-navy-950/95"
      :aria-label="title"
      @keydown="onKey"
      @click.self="close"
    >
      <div v-if="active" class="flex h-full flex-col p-4 md:p-8" @click.self="close">
        <div class="flex items-center justify-between text-white">
          <p class="text-sm text-blue-200" aria-live="polite">{{ current + 1 }} / {{ images.length }}</p>
          <button type="button" class="inline-flex size-11 items-center justify-center hover:text-gold-400" :aria-label="$t('common.close')" @click="close">
            <BrandIcon name="close" />
          </button>
        </div>
        <figure class="flex min-h-0 flex-1 flex-col items-center justify-center gap-4 py-4" @click.self="close">
          <MediaImage
            :key="active.id"
            :image="active.image"
            :alt="active.image.alt || active.caption || title"
            sizes="100vw"
            :fallback-width="2048"
            class="max-h-full w-auto max-w-full object-contain"
          />
          <figcaption v-if="active.caption" class="text-center text-blue-200">{{ active.caption }}</figcaption>
        </figure>
        <div v-if="images.length > 1" class="flex justify-center gap-3">
          <button type="button" class="inline-flex size-12 items-center justify-center border border-white/30 text-white hover:border-gold-400 hover:text-gold-400" :aria-label="$t('common.previous')" @click="step(-1)">
            <BrandIcon name="arrow" class="rotate-180 rtl:rotate-0" />
          </button>
          <button type="button" class="inline-flex size-12 items-center justify-center border border-white/30 text-white hover:border-gold-400 hover:text-gold-400" :aria-label="$t('common.next')" @click="step(1)">
            <BrandIcon name="arrow" class="rtl:rotate-180" />
          </button>
        </div>
      </div>
    </dialog>
  </div>
</template>

<style scoped>
.lightbox[open] {
  animation: lb-in 0.3s ease-out;
}
@keyframes lb-in {
  from {
    opacity: 0;
  }
}
</style>
