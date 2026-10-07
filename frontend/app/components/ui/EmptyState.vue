<script setup lang="ts">
defineProps<{ title?: string; text?: string; tone?: 'light' | 'dark' }>()
</script>

<template>
  <StateBlock kind="empty" :title="title" :text="text" :tone="tone">
    <slot />
  </StateBlock>
</template>
