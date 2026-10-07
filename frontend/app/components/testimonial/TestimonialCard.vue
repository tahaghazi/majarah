<script setup lang="ts">
import type { Testimonial } from '~/types/api'

defineProps<{ testimonial: Testimonial; large?: boolean }>()
</script>

<template>
  <figure class="flex h-full flex-col">
    <svg width="40" height="28" viewBox="0 0 40 28" class="text-gold-500 rtl:-scale-x-100" aria-hidden="true">
      <path fill="currentColor" d="M0 28V16C0 7 5 1.5 15 0l1.5 4C11 5.5 8.5 9 8.5 13H16v15zm24 0V16c0-9 5-14.5 15-16l1 4c-5.5 1.5-8 5-8 9h8v15z" />
    </svg>
    <blockquote :class="['mt-6 flex-1 text-ink', large ? 'font-display text-2xl leading-relaxed font-light' : 'text-lg']">
      <p>{{ testimonial.content }}</p>
    </blockquote>
    <figcaption class="mt-8 flex items-center gap-4">
      <MediaImage
        v-if="testimonial.image"
        :image="testimonial.image"
        :alt="''"
        width="56"
        height="56"
        class="size-14 rounded-full object-cover"
      />
      <div>
        <p class="font-display font-medium text-navy-900">{{ testimonial.name }}</p>
        <p v-if="testimonial.position || testimonial.company" class="text-sm text-muted">
          {{ [testimonial.position, testimonial.company].filter(Boolean).join(' — ') }}
        </p>
      </div>
      <p v-if="testimonial.rating" class="ms-auto flex gap-0.5 text-gold-500" :aria-label="`${testimonial.rating}/5`">
        <BrandIcon v-for="n in testimonial.rating" :key="n" name="star" :size="16" />
      </p>
    </figcaption>
  </figure>
</template>
