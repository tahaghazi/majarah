<script setup lang="ts">
import type { Statistic } from '~/types/api'

defineProps<{ stats: Statistic[] }>()
</script>

<template>
  <section class="border-y border-line bg-surface py-16 md:py-20" aria-labelledby="stats-title">
    <div class="container-site">
      <h2 id="stats-title" class="sr-only">{{ $t('home.stats.title') }}</h2>
      <ul class="grid grid-cols-2 gap-x-8 gap-y-12 lg:grid-cols-4">
        <li v-for="(stat, i) in stats" :key="stat.id" v-reveal="{ delay: i * 80 }">
          <StatItem :stat="stat" />
        </li>
      </ul>
    </div>
  </section>
</template>
