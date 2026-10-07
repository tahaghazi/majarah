<script setup lang="ts">
import type { Testimonial } from '~/types/api'

/** Rendered only when real, client-approved testimonials exist. */
defineProps<{ testimonials: Testimonial[] }>()
</script>

<template>
  <section class="section bg-surface" aria-labelledby="testimonials-title">
    <div class="container-site">
      <SectionHeader id="testimonials-title" :title="$t('home.testimonials.title')" />
      <div class="grid gap-12 lg:grid-cols-12">
        <div v-reveal class="lg:col-span-7">
          <TestimonialCard :testimonial="testimonials[0]!" large />
        </div>
        <ul v-if="testimonials.length > 1" class="grid gap-10 border-line lg:col-span-5 lg:border-s lg:ps-12">
          <li v-for="t in testimonials.slice(1, 3)" :key="t.id" v-reveal>
            <TestimonialCard :testimonial="t" />
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>
