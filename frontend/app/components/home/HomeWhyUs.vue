<script setup lang="ts">
import type { Highlight } from '~/types/api'

defineProps<{ items: Highlight[] }>()
</script>

<template>
  <section class="section blueprint-dark relative isolate overflow-hidden text-white" aria-labelledby="why-title">
    <div class="container-site grid gap-12 lg:grid-cols-12">
      <div class="lg:col-span-4">
        <div class="lg:sticky lg:top-32">
          <SectionHeader id="why-title" tone="dark" :title="$t('home.why.title')" :lead="$t('home.why.lead')" />
        </div>
      </div>
      <ul class="grid gap-x-12 sm:grid-cols-2 lg:col-span-8">
        <li
          v-for="(item, i) in items"
          :key="item.id"
          v-reveal="{ delay: (i % 2) * 90 }"
          class="why-item relative border-t border-white/15 py-8"
        >
          <div class="flex items-center justify-between gap-3">
            <BrandIcon :name="item.icon" :size="40" draw class="text-gold-400" />
            <PlaceholderBadge :show="item.is_placeholder" tone="dark" />
          </div>
          <h3 class="mt-6 font-display text-xl font-medium text-white">{{ item.title }}</h3>
          <p v-if="item.description" class="mt-2 text-blue-200">{{ item.description }}</p>
        </li>
      </ul>
    </div>
  </section>
</template>
