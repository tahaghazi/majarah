<script setup lang="ts">
defineProps<{ title?: string; tone?: 'light' | 'dark' }>()
</script>

<template>
  <StateBlock kind="loading" :title="title" :tone="tone" />
</template>
