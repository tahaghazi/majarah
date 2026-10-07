<script setup lang="ts">
import type { Crumb } from '~/types/ui'

/** Header band for inner pages: breadcrumbs, the page's h1, and a lead. */
defineProps<{ title: string; lead?: string; crumbs?: Crumb[] }>()
</script>

<template>
  <section class="grain relative isolate overflow-hidden bg-navy-950 text-white">
    <BrandLines class="absolute inset-0 -z-10 size-full opacity-45" :tower="false" />
    <div class="container-site pt-[calc(var(--header-h)+2.5rem)] pb-16 md:pt-[calc(var(--header-h)+3.5rem)] md:pb-24">
      <Breadcrumbs v-if="crumbs" :items="crumbs" />
      <div class="mt-10 max-w-3xl md:mt-14">
        <h1 class="font-display text-4xl font-semibold text-white md:text-5xl">{{ title }}</h1>
        <p v-if="lead" class="mt-6 max-w-2xl text-lg text-blue-200">{{ lead }}</p>
        <slot />
      </div>
    </div>
  </section>
</template>
